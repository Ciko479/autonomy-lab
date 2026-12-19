cmake_minimum_required(VERSION 3.28)
project(autonomy_lab LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

include(FetchContent)
FetchContent_Declare(
    googletest
    URL https://github.com/google/googletest/archive/refs/tags/v1.18.0.zip
    DOWNLOAD_EXTRACT_TIMESTAMP TRUE
)
Fetchcontent_MakeAvailable(googletest)

enable_testing()
add_library(geometry src/geometry.cpp)
target_include_directories(geometry PUBLIC include)

add_executable(test_geometry tests/test_geometry.cpp)
target_link_libraries(test_geometry PRIVATE geometry GTest::gtest_main)

include(GoogleTest)
gtest_discover_tests(test_geometry)