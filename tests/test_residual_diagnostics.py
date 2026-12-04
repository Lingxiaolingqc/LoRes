"""Diagnostic reproduction accepts source relocation without weakening identity."""
import contextlib
import copy
import hashlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/part3_improvement/analyze_residual_corrections.py'
spec = importlib.util.spec_from_file_location('residual_diagnostics', SCRIPT)
diagnostic = importlib.util.module_from_spec(spec)
spec.loader.exec_module(diagnostic)

BOUNDARY = 'src/p3_depth/evaluation/boundary.py'
EDGES = 'src/p3_depth/evaluation/edges.py'
LEGACY = 'src/p3_depth/temporal/fusion.py'
MODULES = [
    'src/p3_depth/sample_efficiency/model.py', 'src/p3_depth/residual/model.py',
    'src/p3_depth/adaptation_study/model.py', 'src/p3_depth/adaptation_study/lora.py',
    'src/p3_depth/residual_inputs/data.py', 'src/p3_depth/models/runtime.py',
    'src/p3_depth/data/nyuv2.py', 'src/p3_depth/evaluation/course.py',
    'src/p3_depth/evaluation/depth.py', BOUNDARY, EDGES,
]


class DiagnosticReproduction(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.study = self.root / 'study'
        self.study.mkdir()
        self.out = self.root / 'new_diagnostic'
        for name in MODULES:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((ROOT / name).read_bytes())
        self.cfg = diagnostic.read(diagnostic.CONFIG)
        self.cfg.update(study=str(self.study), output=str(self.out))
        self.config = self.root / 'config.json'
        diagnostic.write_json(self.config, self.cfg)

    def archive(self, *, legacy=False, corrupt=False):
        files = {name: (self.root / name).read_bytes() for name in MODULES}
        if legacy:
            files[BOUNDARY] = files[BOUNDARY].replace(
                b'from p3_depth.evaluation.edges import log_edge_strength',
                b'from p3_depth.temporal.fusion import log_edge_strength')
            files[LEGACY] = files.pop(EDGES)
        train = {'sources': {name: hashlib.sha256(content).hexdigest()
                             for name, content in files.items()}}
        with zipfile.ZipFile(self.study / 'source.zip', 'w') as archive:
            for name, content in files.items():
                if corrupt and name == LEGACY:
                    content += b'\n# Altered archived content\n'
                archive.writestr(name, content)
        return train

    def test_current_layout_does_not_require_legacy_file(self):
        train = self.archive()
        with zipfile.ZipFile(self.study / 'source.zip') as archive:
            self.assertNotIn(LEGACY, archive.namelist())
        self.assertIn(EDGES, diagnostic.verify_numerical_sources(self.root, self.study, train))

    def test_historical_relocation_is_accepted(self):
        train = self.archive(legacy=True)
        diagnostic.verify_numerical_sources(self.root, self.study, train)

    def test_changed_current_numerical_sources_are_rejected(self):
        for name in (MODULES[0], BOUNDARY, EDGES):
            with self.subTest(name=name):
                train = self.archive()
                path = self.root / name
                original = path.read_bytes()
                path.write_bytes(original + b'\n# Unfrozen edit\n')
                with self.assertRaises(AssertionError):
                    diagnostic.verify_numerical_sources(self.root, self.study, train)
                path.write_bytes(original)

    def test_changed_historical_edge_dependency_is_rejected(self):
        train = self.archive(legacy=True)
        path = self.root / EDGES
        path.write_text(path.read_text().replace('return strength', 'return strength * 2'), encoding='utf8')
        with self.assertRaisesRegex(AssertionError, 'edge_strength'):
            diagnostic.verify_numerical_sources(self.root, self.study, train)

    def test_corrupted_historical_archive_is_rejected(self):
        train = self.archive(legacy=True, corrupt=True)
        with self.assertRaisesRegex(AssertionError, 'Archived source changed'):
            diagnostic.verify_numerical_sources(self.root, self.study, train)

    def test_commit_only_change_preserves_original_identity_bytes(self):
        identity = dict(config=self.cfg, checkpoints={'R': 'abc'}, source_sha256={'model': 'def'},
                        analysis_source_sha256='ghi', git_commit='original')
        diagnostic.check_output_identity(self.out, identity, create=True)
        original = (self.out / 'identity.json').read_bytes()
        diagnostic.check_output_identity(self.out, {**identity, 'git_commit': 'documentation_update'}, create=True)
        self.assertEqual((self.out / 'identity.json').read_bytes(), original)
        for name in ('config', 'checkpoints', 'source_sha256', 'analysis_source_sha256'):
            with self.subTest(name=name):
                changed = copy.deepcopy(identity)
                changed[name] = 'changed'
                with self.assertRaisesRegex(AssertionError, '--output'):
                    diagnostic.check_output_identity(self.out, changed, create=True)
                self.assertEqual((self.out / 'identity.json').read_bytes(), original)

    def test_unidentified_nonempty_output_is_preserved(self):
        self.out.mkdir()
        marker = self.out / 'unrelated.txt'
        marker.write_text('keep', encoding='utf8')
        with self.assertRaisesRegex(ValueError, 'not empty'):
            diagnostic.check_output_identity(self.out, {}, create=True)
        self.assertEqual(marker.read_text(), 'keep')
        self.assertFalse((self.out / 'identity.json').exists())

    def test_cli_overrides_paths_without_editing_configuration(self):
        original = self.config.read_bytes()
        with patch.object(diagnostic, 'ROOT', self.root):
            _, cfg, out, study = diagnostic.arguments([
                'preflight', '--config', str(self.config), '--study', 'copied_study', '--output', 'separate_output'])
        self.assertEqual(out, self.root / 'separate_output')
        self.assertEqual(study, self.root / 'copied_study')
        self.assertEqual(cfg['output'], 'separate_output')
        self.assertEqual(self.config.read_bytes(), original)
        self.assertFalse(out.exists())

    def test_cli_rejects_overwriting_or_enclosing_study(self):
        for out in (self.study, self.study / 'inside', self.root):
            with self.subTest(out=out), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    diagnostic.arguments(['preflight', '--config', str(self.config), '--output', str(out)])

    def test_preflight_verifies_complete_fixture_without_writing_output(self):
        train = self.archive()
        diagnostic.write_json(self.study / 'frozen.json', train)
        evaluation = self.root / 'scripts/part3_improvement/evaluate_sample_efficiency.py'
        evaluation.parent.mkdir(parents=True)
        evaluation.write_bytes(b'# Frozen evaluation fixture\n')
        entries = []
        for seed in self.cfg['seeds']:
            for method in self.cfg['methods']:
                run = self.study / 'runs' / f'{method}_n577_seed{seed}'
                run.mkdir(parents=True)
                (run / 'best.pt').write_bytes(f'{method}:{seed}'.encode())
                entries.append({'job': {'method': method, 'count': 577, 'seed': seed},
                                'checkpoints': {'best.pt': diagnostic.sha(run / 'best.pt')}})
                if method == 'S':
                    parent = self.study / 'runs' / f'L_n577_seed{seed}' / 'best.pt'
                    diagnostic.write_json(run / 'config.json', {'parent_lora_sha256': diagnostic.sha(parent)})
        diagnostic.write_json(self.study / 'test_frozen.json', {
            'source_freeze_sha256': diagnostic.sha(self.study / 'frozen.json'),
            'test_ids': list(range(654)), 'fixed_test_preview_ids': self.cfg['fixed_visual_ids'],
            'evaluation_script_sha256': diagnostic.sha(evaluation), 'entries': entries,
        })
        with patch.object(diagnostic, 'ROOT', self.root), patch.object(
                diagnostic.subprocess, 'check_output', return_value='commit\n'):
            diagnostic.initialize(self.cfg, self.out, self.study, self.config, create_identity=False)
        self.assertFalse(self.out.exists())


if __name__ == '__main__':
    unittest.main()
