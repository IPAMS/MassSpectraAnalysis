import h5py
import numpy as np


class Spectrum:
    def __init__(self, ids, mz, scan_times, intensity):
        self.id = ids
        self.mz = mz
        self.scan_times = scan_times
        self.intensity = intensity


class Reader(object):

    def __init__(self, hdf5_file_path):
        self.iter = 0
        self.file = h5py.File(hdf5_file_path, 'r')
        self.spectrum_count = len(self.file['ids'])

    def __next__(self):
        if self.iter < self.spectrum_count:
            result = Spectrum(self.file['ids'][self.iter], self.file['mz'],
                              self.file['scan times'][self.iter], self.file['intensity'][self.iter, :])
            self.iter = self.iter + 1
            return result
        else:
            raise StopIteration

    def __getitem__(self, identifier):
        try:
            if int(identifier) > self.spectrum_count:
                raise Exception("Requested identifier is out of range")
        except Exception:
            pass
        i = identifier - 1
        return Spectrum(self.file['ids'][i], self.file['mz'], self.file['scan times'][i], self.file['intensity'][i, :])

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
                if (time_range is None) or (time_range[0] <= spectrum_hdf.scan_times[0] <= time_range[1]):
                    running_index = __process_single_spectrum_hdf5(spectrum_hdf, result, analysis_fct, running_index)
        else:
            for index in indices:
                spectrum_hdf = hdf5_data[index]
                if (time_range is None) or (time_range[0] <= spectrum_hdf.scan_times[0] <= time_range[1]):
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
            spectrum_hdf.scan_times,
            spectrum_hdf.id)
    )
    running_index += 1
    if running_index % 100 == 0:
        print(running_index)

    return running_index
