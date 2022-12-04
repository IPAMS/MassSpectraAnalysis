"""
High level mass spectra analysis
"""

import MassSpectraAnalysis.mass_spectra_low_level_processing as ms_proc
import numpy as np
import matplotlib.pyplot as plt


def histogram(input_data, bins=100, figsize=(10, 5), xlabel='Total Intensity',
              indices=None, time_range=None, analysis_fct=ms_proc.spectrum_total_sum):

	if type(input_data) is np.ndarray:
		filtered_chromatogram = filter_chromatogram(input_data, indices=indices, time_range=time_range)
		raw_result_values = filtered_chromatogram[:, 1]
	elif type(input_data) is str:
		raw_result_values = ms_proc.process_mzml(input_data, indices=indices,
		                                         time_range=time_range, analysis_fct=analysis_fct)
	else:
		raise ValueError('Illegal input data type for MS histrogram. Input data can be an mzml file path or a'
		                 'chromatographic data set (scan time - value pairs in an array)')

	plt.figure(figsize=figsize)
	plt.hist(raw_result_values, bins=bins)
	plt.xlabel(xlabel)
	plt.ylabel('Frequency')


def filter_chromatogram(chromatogram, indices=None, time_range=None):

	if indices is not None:
		chromatogram_index_filtered = chromatogram[indices, :]
	else:
		chromatogram_index_filtered = chromatogram

	if time_range is not None:
		time_selected_indices = np.where(np.logical_and(
			time_range[0] <= chromatogram_index_filtered[:, 0],
			chromatogram_index_filtered[:, 0] <= time_range[1]))[0]

		chromatogram_filtered = chromatogram_index_filtered[time_selected_indices, :]
	else:
		chromatogram_filtered = chromatogram_index_filtered

	return chromatogram_filtered
