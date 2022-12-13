import h5py
import numpy as np


class Spectrum:
    def __init__(self, identifier, mz, scan_time, intensity):
        self.identifier = identifier
        self.mz = mz
        self.scan_time = scan_time
        self.intensity = intensity


class Reader(object):

    def __init__(self, hdf5_file_path):
        self.iter = 0
        self.file = h5py.File(hdf5_file_path, 'r')
        self.spectrum_count = len(self.file['spectra'])

    def __next__(self):
        if self.iter < self.spectrum_count:
            result = self.__getitem__(self.iter)
            self.iter = self.iter + 1
            return result
        else:
            raise StopIteration

    def __getitem__(self, index):
        try:
            if index > self.spectrum_count:
                raise Exception("Requested index is out of range")
        except Exception:
            pass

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


def process_hdf5(hdf5_file_path, analysis_fct, indices, time_range, return_numpy):
    result = []
    with Reader(hdf5_file_path) as hdf5_data:
        running_index = 0
        if indices is None:
            for spectrum_hdf in hdf5_data:
                if (time_range is None) or (time_range[0] <= spectrum_hdf.scan_time[0] <= time_range[1]):
                    running_index = __process_single_spectrum_hdf5(spectrum_hdf, result, analysis_fct, running_index)
        else:
            for index in indices:
                spectrum_hdf = hdf5_data[index]
                if (time_range is None) or (time_range[0] <= spectrum_hdf.scan_time[0] <= time_range[1]):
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
    if running_index % 100 == 0:
        print(running_index)

    return running_index
