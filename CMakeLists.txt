set(CMAKE_TOOLCHAIN_FILE "C:/Users/maana/vcpkg/scripts/buildsystems/vcpkg.cmake" CACHE STRING "Vcpkg toolchain file")
set(VCPKG_TARGET_TRIPLET "x64-windows-static" CACHE STRING "Vcpkg target triplet")

cmake_minimum_required(VERSION 3.17)
project(pathfinding)

set(CMAKE_CXX_STANDARD 20)

set(PYBIND11_FINDPYTHON ON)

find_package(Python3 REQUIRED COMPONENTS Interpreter Development)

find_package(pybind11 CONFIG REQUIRED)

pybind11_add_module(pathfinding utils/pathfinding.cpp)

target_compile_definitions(pathfinding PRIVATE VERSION_INFO=${EXAMPLE_VERSION_INFO})
target_compile_features(pathfinding PRIVATE cxx_std_17)

# For static linking specifically:
set_target_properties(pathfinding PROPERTIES
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN YES)
