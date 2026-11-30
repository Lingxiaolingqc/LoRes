"""Check fixed temporal denominators and missing/shifted depth boundary penalties."""
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from p3_depth.evaluation.boundary import evaluate_boundary


class VideoMetricTests(unittest.TestCase):




    def test_boundary_perfect_shifted_and_missing(self):
        gt=np.ones((20,30),np.float32);gt[:,15:]=2
        v=np.ones_like(gt,bool)
        perfect=evaluate_boundary(gt,gt,v,v)
        self.assertEqual(perfect['f1'],1);self.assertEqual(perfect['gt_to_prediction_capped_distance_px'],0)
        shifted=np.ones_like(gt);shifted[:,20:]=2
        shifted_scores=evaluate_boundary(shifted,gt,v,v)
        self.assertEqual(shifted_scores['f1'],0)
        self.assertAlmostEqual(shifted_scores['gt_to_prediction_capped_distance_px'],4.5)
        missing=evaluate_boundary(np.full_like(gt,np.nan),gt,v,np.zeros_like(v))
        self.assertEqual(missing['gt_edge_pixels'],perfect['gt_edge_pixels'])
        self.assertEqual(missing['recall'],0);self.assertEqual(missing['gt_to_prediction_capped_distance_px'],10)


if __name__=='__main__':
    unittest.main()
