#include "geometry.hpp"

#include <cmath> 

namespace al {

double distance(double x1, double y1, double x2, double y2) {
    return std::hypot(x2 - x1, y2 - y1);
}

}   // namespace al