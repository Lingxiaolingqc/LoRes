import unittest
import numpy as np
from p3_depth.application import background_blur, metric_background_blur


class ApplicationTests(unittest.TestCase):
    def test_near_unchanged_far_blurred_and_invalid_unchanged(self):
        grid=(np.indices((24,32)).sum(axis=0)%2*255).astype(np.uint8)
        rgb=np.repeat(grid[...,None],3,axis=2);valid=np.ones(grid.shape,bool)
        near,weight=background_blur(rgb,np.ones(grid.shape),valid,[0,1])
        np.testing.assert_array_equal(near,rgb);self.assertFalse(weight.any())
        far,weight=background_blur(rgb,np.zeros(grid.shape),valid,[0,1])
        self.assertLess(float(far.std()),float(rgb.std())/10)
        self.assertTrue((weight==1).all())
        missing,weight=background_blur(rgb,np.full(grid.shape,np.nan),valid,[0,1])
        np.testing.assert_array_equal(missing,rgb);self.assertFalse(weight.any())

    def test_metric_bounds_and_invalid_depths(self):
        grid=(np.indices((24,32)).sum(axis=0)%2*255).astype(np.uint8)
        rgb=np.repeat(grid[...,None],3,axis=2);v=np.ones(grid.shape,bool)
        sharp,w=metric_background_blur(rgb,np.full(grid.shape,2.),v)
        np.testing.assert_array_equal(sharp,rgb);self.assertFalse(w.any())
        blurred,w=metric_background_blur(rgb,np.full(grid.shape,4.),v)
        self.assertTrue((w==1).all());self.assertLess(float(blurred.std()),float(rgb.std())/10)
        _,w=metric_background_blur(rgb,np.full(grid.shape,3.),v)
        np.testing.assert_allclose(w,.5)
        for x in [0.,-1.,np.nan,np.inf]:
            safe,w=metric_background_blur(rgb,np.full(grid.shape,x),v)
            np.testing.assert_array_equal(safe,rgb);self.assertFalse(w.any())
        with self.assertRaises(ValueError):metric_background_blur(rgb,np.ones(grid.shape),v,4,2)

    def test_fixed_limits_preserve_frame_to_frame_depth_change(self):
        rgb=np.zeros((12,16,3),np.uint8);valid=np.ones((12,16),bool)
        _,a=background_blur(rgb,np.full(valid.shape,.4),valid,[0,1])
        _,b=background_blur(rgb,np.full(valid.shape,.8),valid,[0,1])
        self.assertTrue((a==1).all());self.assertFalse(b.any())


if __name__=='__main__':unittest.main()
