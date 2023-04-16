import MassSpectraAnalysis.hdf5 as ms_hdf5
import MassSpectraAnalysis.mzml as ms_mzml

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
        self.scan_time = scan_time * 1000.0 # convert to milliseconds
        self.intensity = intensity


def construct_spectrum_object_from_spectrum(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> Spectrum:
    """
    Constructs a spectrum object from the raw spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Scan Time for the individual spectrum
    :param identifier: Identifier (ID) of the spectrum
    :return: Spectrum object
    """
    return Spectrum(identifier, np.array(mz), scan_time, np.array(intens))


class Measurement:
    """
    Simple measurement class
    """

    def __init__(self, data_file_path, spectra=None):

        if data_file_path:
            if data_file_path.endswith(".hdf5") or data_file_path.endswith(".h5"):
                self.spectra = ms_hdf5.process_hdf5(data_file_path, construct_spectrum_object_from_spectrum, None, None, False)
            elif data_file_path.endswith(".mzml") or data_file_path.endswith(".mzML"):
                self.spectra = ms_mzml.process_mzml(data_file_path, construct_spectrum_object_from_spectrum, None, None, False)
            else:
                raise ValueError('Data File Type is not supported')
        elif spectra:
            self.spectra = spectra
        else:
            raise ValueError('No data file and no spectra provided to construct Measurement')

        self.scan_times = np.array([spec.scan_time for spec in self.spectra])
        self.spectrum_count = len(self.spectra)

        self._iter: int = 0

    def __len__(self):
        return len(self.spectra)

    def __getitem__(self, index):
        if isinstance(index, int):
            return self.spectra[index]
        elif isinstance(index, slice):
            start, stop, step = index.indices(len(self))
            spectra = [self[i] for i in range(start, stop, step)]
            return Measurement(None, spectra=spectra)
        elif isinstance(index, tuple):
            spectra = [self[i] for i in index]
            return Measurement(None, spectra=spectra)
        else:
            raise TypeError('Invalid argument type: {}'.format(type(index)))

    def get_index_from_scan_time(self, scan_time):
        index = np.searchsorted(self.scan_times, scan_time)
        return index

    def time_range(self, time_range_start, time_range_stop):
        start, stop = (self.get_index_from_scan_time(time_range_start), self.get_index_from_scan_time(time_range_stop))
        result = Measurement(None, spectra= self.spectra[start:stop])

        return result

    def extract_spectra(self, indices):
        sl = slice(indices)
        result = Measurement(None, spectra=self.spectra[sl])

        return result

