cmake_minimum_required(VERSION 3.15...3.28)
project(${SKBUILD_PROJECT_NAME} LANGUAGES CXX)

# Find Python and the binding library (e.g., pybind11)
find_package(Python COMPONENTS Interpreter Development.Module REQUIRED)
find_package(pybind11 CONFIG REQUIRED)

# Define your extension module (must match the name used in your C++ script)
pybind11_add_module(performance_native cpp/ms_analysis.cpp)

# Install the compiled module directly into your Python package directory
install(TARGETS performance_native DESTINATION MassSpectraAnalysis)