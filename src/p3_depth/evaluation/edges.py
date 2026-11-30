"""Four-neighbour depth discontinuities shared by depth evaluation."""
import numpy as np


def edge_strength(values,valid):
    strength=np.zeros_like(values,dtype=np.float32)
    for axis in (0,1):
        left,right=[slice(None)]*2,[slice(None)]*2
        left[axis],right[axis]=slice(None,-1),slice(1,None)
        left,right=tuple(left),tuple(right)
        diff=np.where(valid[left]&valid[right],np.abs(values[left]-values[right]),0)
        strength[left]=np.maximum(strength[left],diff)
        strength[right]=np.maximum(strength[right],diff)
    return strength


def log_edge_strength(depth,valid):
    return edge_strength(np.log(np.where(valid,depth,1)).astype(np.float32),valid)
