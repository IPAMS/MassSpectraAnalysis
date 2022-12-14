"""
High level chromatogram data analysis and processing
"""

import MassSpectraAnalysis.ms_basic_processing as ms_proc
import MassSpectraAnalysis.spectrum_tools as spec_tools
import numpy as np
import matplotlib.pyplot as plt


def chromatogram_tic(ms_data_file_path):
	return ms_proc.process_file(ms_data_file_path, analysis_fct=spec_tools.spectrum_intensity_chromatogram)


def save_chromatogram(chromatogram_file_path, chromatogram):
	np.save(chromatogram_file_path, chromatogram)


def load_chromatogram(chromatogram_file_path):
	return np.load(chromatogram_file_path+'.npy')


def filter_chromatogram(chromatogram, indices=None, time_range=None, filter_function=None):

	if indices is not None:
		chrom_index_filtered = chromatogram[indices, :]
	else:
		chrom_index_filtered = chromatogram

	if time_range is not None:
		time_selected_indices = np.where(np.logical_and(
			time_range[0] <= chrom_index_filtered[:, 0],
			chrom_index_filtered[:, 0] <= time_range[1]))[0]

		chrom_index_time_filtered = chrom_index_filtered[time_selected_indices, :]
	else:
		chrom_index_time_filtered = chrom_index_filtered

	if filter_function is not None:
		selected = np.apply_along_axis(filter_function, 1, chrom_index_time_filtered)
		chrom_filtered = chrom_index_time_filtered[selected]
	else:
		chrom_filtered = chrom_index_time_filtered

	return chrom_filtered


def histogram(input_data, bins=100, figsize=(10, 5), intensity_label='Total Intensity',
              indices=None, time_range=None, analysis_fct=spec_tools.spectrum_intensity_chromatogram,
              show_chromatogram=False, title=None):

	if type(input_data) is np.ndarray:
		chromatogram = filter_chromatogram(input_data, indices=indices, time_range=time_range)
	elif type(input_data) is str:
		chromatogram = ms_proc.process_file(input_data, identifiers=indices,
		                                    time_range=time_range, analysis_fct=analysis_fct)
	else:
		raise ValueError('Illegal input data type for MS histogram. Input data can be an mzml file path or a'
		                 'chromatographic data set (scan time - value pairs in an array)')

	plt.figure(figsize=figsize)
	if show_chromatogram:
		plt.subplot(2, 1, 1)

	plt.hist(chromatogram[:, 1], bins=bins)
	plt.xlabel(intensity_label)
	plt.ylabel('Frequency')

	if show_chromatogram:
		plt.subplot(2, 1, 2)
		plt.plot(chromatogram[:, 0], chromatogram[:, 1])
		plt.ylabel(intensity_label)
		plt.xlabel('Sample Time')

	if title:
		plt.suptitle(title)
	plt.tight_layout()
