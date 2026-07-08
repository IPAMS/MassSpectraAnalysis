#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <utility> // For std::pair
#include <algorithm>

namespace py = pybind11;

/**
* Sum a spectrum with gaps along the m/z vector into a pre existing spectrum with uniform m/z vector
* @param uniform_mz The uniform m/z vector
* @param summed_intens The intensity values of the "full" spectrum with uniform m/z vector
* @param spectrum_mz The m/z vector of the spectrum to be summed
* @param spectrum_intens The intensity values of the spectrum to be summed
*
* @return nothing (the uniform intensity data is changed in place)
*/

void sum_spectrum_into_uniform_spectrum(
	py::array_t<double, py::array::c_style> uniform_mz,
	py::array_t<double, py::array::c_style> summed_intens,
    py::array_t<double, py::array::c_style> spectrum_mz,
    py::array_t<double, py::array::c_style> spectrum_intens)
{
    // Request buffer info to access raw data pointers and shapes
    py::buffer_info buf_uniform_mz = uniform_mz.request();
    py::buffer_info buf_summed_intens = summed_intens.request();
    py::buffer_info buf_spectrum_mz = spectrum_mz.request();
    py::buffer_info buf_spectrum_intens = spectrum_intens.request();

    if (buf_uniform_mz.ndim != 1 || buf_summed_intens.ndim != 1 ||
       buf_spectrum_mz.ndim != 1 || buf_spectrum_intens.ndim != 1) {
        throw std::runtime_error("Number of dimensions must be 1");
    }
    if (buf_uniform_mz.shape[0] != buf_summed_intens.shape[0]) {
        throw std::runtime_error("Input shapes uniform_mz and summed_intens must match");
    }
	if (buf_spectrum_mz.shape[0] != buf_spectrum_intens.shape[0]) {
        throw std::runtime_error("Input shapes spectrum_mz and spectrum_intens must match");
    }


    double* p_uniform_mz = static_cast<double*>(buf_uniform_mz.ptr);
    double* p_summed_intens = static_cast<double*>(buf_summed_intens.ptr);
    double* p_spectrum_mz = static_cast<double*>(buf_spectrum_mz.ptr);
    double* p_spectrum_intens = static_cast<double*>(buf_spectrum_intens.ptr);

	size_t uniform_size = buf_uniform_mz.shape[0];
    size_t spectrum_size = buf_spectrum_mz.shape[0];
    // sort spectrum samples into given mz vector
    for (size_t i = 0; i < spectrum_size; ++i) {
    	double mz = p_spectrum_mz[i];
    	auto lower_bound = std::lower_bound(p_uniform_mz, p_uniform_mz + uniform_size, mz);
    	std::size_t index = lower_bound - p_uniform_mz;
    	if (index < uniform_size) {
    		p_summed_intens[index] += p_spectrum_intens[i];
		}
		//p_uniform_mz[i] = p_spectrum_mz[i] + 1.0;
		//p_summed_intens[i] = p_spectrum_intens[i] + 10.0;
    }
}

// The module name here must match the library name in CMake
PYBIND11_MODULE(performance_native, m) {
    m.doc() = "Native module for high performance calculations";
    m.def("sum_spectrum_into_uniform_spectrum", &sum_spectrum_into_uniform_spectrum, "Sum a spectrum with gaps along the m/z vector into a pre existing spectrum with uniform m/z vector");
}