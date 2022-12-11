import h5py
import numpy as np


# def sum_mass_spectrum_from_hdf5(mzml_file_path, selected_spectra_ids, figsize=(10, 5), normalized=False):
# 	import MassSpectraAnalysis.ms_analysis as ms_analysis  # circular import problem
#
# 	summed_mass_spectrum = calculate_summed_mass_spectrum_from_hdf5(mzml_file_path, selected_spectra_ids)
# 	ms_analysis.plot_mass_spectrum(summed_mass_spectrum, figsize=figsize, normalized=normalized)
#
#
# def calculate_summed_mass_spectrum_from_hdf5(mzml_file_path, selected_spectra_ids):
# 	import MassSpectraAnalysis.ms_basic_processing as ms_processing  # circular import problem
#
# 	mz = ms_processing.process_hdf5(mzml_file_path, analysis_fct=ms_processing.spectrum_mz, indices=[1])[0]
# 	intensities = ms_processing.process_hdf5(mzml_file_path, analysis_fct=ms_processing.spectrum_intensities,
# 	                                   indices=selected_spectra_ids)
#
# 	summed_intensities = np.sum(intensities, axis=0)
# 	return {'mz': mz, 'intens': summed_intensities}

class Spectrum:
	def __init__(self, ids, mz, scan_times, intensity):
		self.id = ids
		self.mz = mz
		self.scan_times = scan_times
		self.intensity = intensity


class Reader(object):

	def __init__(self, hdf5_file_path):
		with h5py.File(hdf5_file_path, 'r') as hdf5file:
			self.iter = 0
			self.spectrum_count = len(hdf5file['ids'])
			self.mz = hdf5file['mz']
			self.ids = hdf5file['ids']
			self.scan_times = hdf5file['scan times']
			self.intensity = hdf5file['intensity']
			self.data = []
			for i in range(0, self.spectrum_count):
				spec = Spectrum(self.ids[i], self.mz[:], self.scan_times[i], self.intensity[i, :])
				self.data.append(spec)

	def __next__(self):
		if self.iter < self.spectrum_count:
			self.iter = self.iter+1
			return self.data[self.iter]
		else:
			raise StopIteration

	def __getitem__(self, identifier):
		try:
			if int(identifier) > self.spectrum_count:
				raise Exception("Requested identifier is out of range")
		except Exception:
			pass
		spec = self.data[identifier-1]
		return spec

	def __enter__(self):
		return self

	def __exit__(self, exc_type, exc_val, exc_tb):
		pass

	def __iter__(self):
		return self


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
	if running_index % 5000 == 0:
		print(running_index)

	return running_index
