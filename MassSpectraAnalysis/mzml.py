
import pymzml
import MassSpectraAnalysis.spectrum_tools as spec_tools
import numpy as np
from typing import Optional, Callable, Iterable, Union


def process_mzml(mzml_file_path: str, analysis_fct: Optional[Callable], indices: Optional[Iterable],
                 time_range: Optional[tuple], return_numpy: bool) -> Union[list, np.ndarray]:
    """
    Processes spectra in a mzml file with an arbitrary analysis function

    (see docstring of MassSpectraAnalysis.ms_basic_processing.process_file for details of MS analysis functions)

    :param mzml_file_path: Path of the mzml file to process
    :param analysis_fct: An arbitrary analysis function which transforms a mass spectrum to a result value (see above)
    :param indices: Optional array of spectrum identifiers to process. A subset of spectra can be selected for analysis by
        specifying them with their identifiers. If None, all spectra in the mzml files are processed
    :param time_range: Optional Acan / Acquisition time range to process: Tuple with (start time, stop time)
    :param return_numpy: If True a numpy array with the result data is returned, if False a generic python list
        with the result data is returned
    :return: Numpy array or list with result data
    """
    result = []
    with pymzml.run.Reader(mzml_file_path) as mzml_data:

        running_index = 0
        if indices is None:
            for spectrum_mzml in mzml_data:
                if (time_range is None) or (time_range[0] <= spectrum_mzml.scan_time[0] <= time_range[1]):
                    running_index = __process_single_spectrum(spectrum_mzml, result, analysis_fct, running_index)
        else:
            for index in indices:
                spectrum_mzml = mzml_data[index]
                if (time_range is None) or (time_range[0] <= spectrum_mzml.scan_time[0] <= time_range[1]):
                    running_index = __process_single_spectrum(spectrum_mzml, result, analysis_fct, running_index)

    if return_numpy:
        return np.array(result)
    else:
        return result


def __process_single_spectrum(spectrum_mzml, result, analysis_fct, running_index):
    result.append(
        analysis_fct(
            spectrum_mzml.mz,
            spectrum_mzml.i,
            spectrum_mzml.scan_time[0],
            spectrum_mzml.ID)
    )
    running_index += 1
    if running_index % 5000 == 0:
        print(running_index)

    return running_index
