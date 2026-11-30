"""Inspect fixed and consecutive frames from the saved DA V2 baseline."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import argparse
from _common import repo_path
from _video_analysis import analyze
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',default='outputs/shared/video_cache/course_rollercoaster_70')
    p.add_argument('--run',default='outputs/part1_baseline/dav2_relative/test/course_rollercoaster_70')
    p.add_argument('--output-dir',default='outputs/part1_baseline/dav2_relative/test/course_rollercoaster_70/submission_analysis')
    a=p.parse_args();analyze(repo_path(a.cache),[repo_path(a.run)],repo_path(a.output_dir),['DA V2 Small'])
    print('PASS frame-wise qualitative evidence')
if __name__=='__main__':main()
