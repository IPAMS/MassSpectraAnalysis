#include <pybind11/pybind11.h>

int add(int i, int j) {
    return i + 4*j;
}

// The module name here must match the library name in CMake
PYBIND11_MODULE(performance_native, m) {
    m.doc() = "Native module for high performance calculations";
    m.def("add", &add, "A function that adds two numbers in a weird way (demonstration)");
}