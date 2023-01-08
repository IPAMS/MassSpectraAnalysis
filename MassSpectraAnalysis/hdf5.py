import h5py
import numpy as np
from typing import Union, Callable, Iterable, Optional


class Spectrum:
    """
    Simple mass spectrum class
    """

    def __init__(self, identifier: Union[str, int], mz: np.ndarray, scan_time: float, intensity: np.ndarray):
        """
        Default constructor

        :param identifier: Identifier of the spectrum
        :param mz: m/z vector of the spectrum
        :param scan_time: Scan time of the spectrum
        :param intensity: Intensity vector of the Spectrum
        """
        self.identifier = identifier
        self.mz = mz
        self.scan_time = scan_time
        self.intensity = intensity


class Reader(object):
    """
    HDF 5 file reader interface
    """

    def __init__(self, hdf5_file_path):
        """
        Reader constructor

        :param hdf5_file_path: Path to a HDF5 file to read / open
        """
        self.iter: int = 0
        self.file: h5py.File = h5py.File(hdf5_file_path, 'r')
        self.spectrum_count: int = len(self.file['spectra'])

    def __next__(self):
        if self.iter < self.spectrum_count:
            result = self.__getitem__(self.iter)
            self.iter = self.iter + 1
            return result
        else:
            raise StopIteration

    def __getitem__(self, index):
        if index > self.spectrum_count:
            raise ValueError("Requested index is out of range")

        spectrum_dataset = self.file['spectra'][str(index)]
        return Spectrum(spectrum_dataset.attrs['id'], self.file['mz'], self.file['scan times'][index], spectrum_dataset)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def __iter__(self):
        return self

    def get_spectrum_count(self):
        return self.spectrum_count


def process_hdf5(hdf5_file_path: str, analysis_fct: Callable,
                 identifiers: Optional[Iterable], time_range: Optional[tuple],
                 return_numpy:bool) -> Union[list, np.ndarray]:
    """
    Processes spectra in a MassSpectraAnalysis styled HDF5 file with an arbitrary analysis function

    (see docstring of MassSpectraAnalysis.ms_basic_processing.process_file for details of MS analysis functions)

    :param mzml_file_path: Path of the HDF5 file to process
    :param analysis_fct: An arbitrary analysis function which transforms a mass spectrum to a result value (see above)
    :param identifiers: Optional array of spectrum identifiers to process. A subset of spectra can be selected for analysis by
        specifying them with their identifiers. If None, all spectra in the hdf5 files are processed
    :param time_range: Optional Acquisition time range to process: Tuple with (start time, stop time), if None the
        whole scan time range is processed
    :param return_numpy: If True a numpy array with the result data is returned, if False a generic python list
        with the result data is returned
    :return: Numpy array or list with result data
    """
    result = []
    with Reader(hdf5_file_path) as hdf5_data:
        running_index = 0
        if identifiers is None:
            for spectrum_hdf in hdf5_data:
                if (time_range is None) or (time_range[0] <= spectrum_hdf.scan_time <= time_range[1]):
                    running_index = __process_single_spectrum_hdf5(spectrum_hdf, result, analysis_fct, running_index)
        else:
            for identifier in identifiers:
                spectrum_hdf = hdf5_data[identifier-1]
                if spectrum_hdf.identifier != identifier:
                    raise ValueError('Identifier not found (Unexpected identifier scheme)')

                if (time_range is None) or (time_range[0] <= spectrum_hdf.scan_time <= time_range[1]):
                    running_index = __process_single_spectrum_hdf5(spectrum_hdf, result, analysis_fct, running_index)

    if return_numpy:
        return np.array(result)
    else:
        return result


def __process_single_spectrum_hdf5(spectrum_hdf, result, analysis_fct, running_index):
    result.append(
        analysis_fct(
            spectrum_hdf.mz,
            spectrum_hdf.intensity,
            spectrum_hdf.scan_time,
            spectrum_hdf.identifier)
    )
    running_index += 1
    if running_index % 5000 == 0:
        print(running_index)

    return running_index
