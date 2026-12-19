import numpy as np

def distance(p, q):
    """"Euclidean distance between two points."""
    return float(np.linalg.norm(np.asarray(p) - np.asarray(q)))
