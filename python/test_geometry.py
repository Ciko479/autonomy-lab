from geometry import distance

def test_distance_3_4_5():
    assert distance([0, 0], [3, 4]) == 5.0

def test_distance_to_self_is_zero():
    assert distance([1, 2], [1, 2]) == 0.0