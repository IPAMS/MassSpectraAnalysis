import h5py
import numpy as np
from MassSpectraAnalysis.data_types import Spectrum
from typing import Union, Callable, Iterable, Optional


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
        self.legacy_file: bool = False
        if 'uniform_spectra' in self.file.attrs.keys():
            self.uniform_spectra_file: bool = (self.file.attrs['uniform_spectra'])
        else:
            self.uniform_spectra_file: bool = True
            self.legacy_file: bool = True

        if self.legacy_file:
            self._union_mz = np.array(self.file['mz'])
        else:
            self._union_mz = np.array(self.file['union_mz'])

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

        spectrum_group = self.file['spectra'][str(index)]

        if self.legacy_file:
            intensity = spectrum_group
        else:
            intensity = np.array(spectrum_group['intensity'])

        if self.uniform_spectra_file:
            mz = self._union_mz
        else:
            mz = np.array(spectrum_group['mz'])

        scan_time = self.file['scan times'][index]

        return Spectrum(spectrum_group.attrs['id'], mz, scan_time, intensity)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def __iter__(self):
        return self

    def get_spectrum_count(self):
        return self.spectrum_count

    def union_mz(self):
        return self._union_mz


def hdf5_file_structure(file_path: str):
    with Reader(file_path) as hdf5_data:
        uniform_file = hdf5_data.uniform_spectra_file
        union_mz = hdf5_data.union_mz()

    return {'uniform_file': uniform_file, 'union_mz':union_mz, 'spectrum_count': hdf5_data.get_spectrum_count()}


def process_hdf5(hdf5_file_path: str, analysis_fct: Callable,
                 identifiers: Optional[Iterable], time_range: Optional[tuple],
                 return_numpy:bool, progress_step=5000) -> Union[list, np.ndarray]:
    """
    Processes spectra in a MassSpectraAnalysis styled HDF5 file with an arbitrary analysis function

    (see docstring of MassSpectraAnalysis.ms_basic_processing.process_file for details of MS analysis functions)

    :param file_path: Path of the HDF5 file to process
    :param analysis_fct: An arbitrary analysis function which transforms a mass spectrum to a result value (see above)
    :param identifiers: Optional array of spectrum identifiers to process. A subset of spectra can be selected for analysis by
        specifying them with their identifiers. If None, all spectra in the hdf5 files are processed
    :param time_range: Optional Acquisition time range to process: Tuple with (start time, stop time), if None the
        whole scan time range is processed
    :param return_numpy: If True a numpy array with the result data is returned, if False a generic python list
        with the result data is returned
    :param progress_step: Number of processed spectra after which the current spectrum number is printed to the console
        as progress indicator
    :return: Numpy array or list with result data
    """
    result = []
    with Reader(hdf5_file_path) as hdf5_data:
        running_index = 0
        if identifiers is None:
            for spectrum_hdf in hdf5_data:
                if (time_range is None) or (time_range[0] <= spectrum_hdf.scan_time <= time_range[1]):
                    running_index = __process_single_spectrum_hdf5(spectrum_hdf, result, analysis_fct, running_index, progress_step)
        else:
            for identifier in identifiers:
                spectrum_hdf = hdf5_data[identifier]
                if spectrum_hdf.identifier != identifier:
                    raise ValueError('Identifier not found (Unexpected identifier scheme)')

                if (time_range is None) or (time_range[0] <= spectrum_hdf.scan_time <= time_range[1]):
                    running_index = __process_single_spectrum_hdf5(spectrum_hdf, result, analysis_fct, running_index, progress_step)

    if return_numpy:
        return np.array(result)
    else:
        return result


def __process_single_spectrum_hdf5(spectrum_hdf, result, analysis_fct, running_index, progress_step):
    result.append(
        analysis_fct(
            spectrum_hdf.mz,
            spectrum_hdf.intensity,
            spectrum_hdf.scan_time,
            spectrum_hdf.identifier)
    )
    running_index += 1
    if running_index % progress_step == 0:
        print(running_index)

    return running_index
