
import pymzml
import MassSpectraAnalysis.spectrum_tools as spec_tools
import numpy as np


def process_mzml(mzml_file_path, analysis_fct, indices, time_range, return_numpy):
    """
    Processes spectra in a mzml file with an arbitrary analysis function

    Spectrum analysis functions are functions which take a mass spectrum and transforms the spectrum into a result value.
    The result value can be either a scalar or a vector of, mostly numeric,  values. Analysis functions have the
    following signature:

    mz: np.ndarray, intens: np.ndarray, scan_time: tuple, identifier: int

    with
      + mz, the m/z axis
      + intens, the intensities for individual m/z values
      + scan_time, a tuple with the acquisition / scan time of the spectrum and a unit identifier
      + identifier, the running identifier of the spectrum


    :param mzml_file_path: Path of the mzml file to process
    :param analysis_fct: An arbitrary analysis function which transforms a mass spectrum to a result value (see above)
    :param indices: Optional array of spectrum identifiers to process. A subset of spectra can be selected for analysis by
        specifying them with their identifiers. If None, all spectra in the mzml files are processed
    :param time_range: Scan / Acquisition time range to process: Tuple with (start time, stop time)
    :return: Numpy array with the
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
