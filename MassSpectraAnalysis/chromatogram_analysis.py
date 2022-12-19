"""
High level chromatogram data analysis and processing
"""

import MassSpectraAnalysis.ms_basic_processing as ms_proc
import MassSpectraAnalysis.spectrum_tools as spec_tools
import numpy as np
import matplotlib.pyplot as plt


def chromatogram_tic(ms_data_file_path):
	return ms_proc.process_file(ms_data_file_path, analysis_fct=spec_tools.spectrum_intensity_chromatogram)


def chromatogram_extracted_ion_current(ms_data_file_path, min_mz, max_mz):
	mz = ms_proc.process_file(ms_data_file_path, analysis_fct=spec_tools.spectrum_mz, identifiers=[1])[0]
	index_min_mz = np.searchsorted(mz, min_mz)
	index_max_mz = np.searchsorted(mz, max_mz)

	def spectrum_eic_chromatogram(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:
		return scan_time, np.sum(intens[index_min_mz:index_max_mz]), identifier

	return ms_proc.process_file(ms_data_file_path, analysis_fct=spectrum_eic_chromatogram)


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


def plot_histogram(input_data, bins=100, figsize=(10, 5), intensity_label='Total Intensity', labels=None,
                   indices=None, time_range=None, analysis_fct=spec_tools.spectrum_intensity_chromatogram,
                   show_chromatogram=False, title=None):

	if type(input_data) is not list:
		input_data = [input_data]

	if show_chromatogram:
		fig, axs = plt.subplots(2, 1, figsize=figsize)
	else:
		fig, ax = plt.subplots(1, 1, figsize=figsize)
		axs = [ax]

	for i, dat in enumerate(input_data):
		if type(dat) is np.ndarray:
			chromatogram = filter_chromatogram(dat, indices=indices, time_range=time_range)
		elif type(dat) is str:
			chromatogram = ms_proc.process_file(dat, identifiers=indices,
			                                    time_range=time_range, analysis_fct=analysis_fct)
		else:
			raise ValueError('Illegal input data type for MS plot_histogram. Input data can be an mzml file path or a'
			                 'chromatographic data set.')

		if labels:
			label = labels[i]
		else:
			label = None

		axs[0].hist(chromatogram[:, 1], bins=bins, label=label)

		if show_chromatogram:
			axs[1].plot(chromatogram[:, 0], chromatogram[:, 1], label=label)

	axs[0].set_xlabel(intensity_label)
	axs[0].set_ylabel('Frequency')

	if show_chromatogram:
		axs[1].set_ylabel(intensity_label)
		axs[1].set_xlabel('Sample Time')

	if labels:
		axs[0].legend()

	if title:
		fig.suptitle(title)

	fig.tight_layout()


def plot_chromatogram(input_data,
                      figsize=(10, 5), plot_mode='lin', intensity_label='Total Intensity', labels=None, title=None,
                      indices=None, time_range=None):
	if type(input_data) is not list:
		input_data = [input_data]

	fig, ax = plt.subplots(1, 1, figsize=figsize)

	if plot_mode == 'lin':
		plot_fct = ax.plot
	elif plot_mode == 'log':
		plot_fct = ax.semilogy
	else:
		raise ValueError('Illegal plot mode, only lin and log are supported')

	for i, dat in enumerate(input_data):
		chromatogram = filter_chromatogram(dat, indices=indices, time_range=time_range)

		if labels:
			label = labels[i]
		else:
			label = None

		plot_fct(chromatogram[:, 0], chromatogram[:, 1], label=label)

	ax.set_ylabel(intensity_label)
	ax.set_xlabel('Sample Time')

	if labels:
		ax.legend()

	if title:
		fig.suptitle(title)




