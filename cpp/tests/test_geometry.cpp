#include <gtest/gtest.h>

#include "geometry.hpp"

TEST(geometry, DistanceOfThreeFourFiveTriangle) {
    EXPECT_DOUBLE_EQ(al::distance(0.0, 0.0, 3.0, 4.0), 5.0);
}

TEST(geometry, DistanceOfSelfIsZero) {
    EXPECT_DOUBLE_EQ(al::distance(1.5, -2.0, 1.5, -2.0), 0.0);
}