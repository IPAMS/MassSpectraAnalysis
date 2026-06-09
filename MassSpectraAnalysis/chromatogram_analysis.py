"""
High level chromatogram data analysis and processing
"""

import MassSpectraAnalysis.ms_basic_processing as ms_proc
import MassSpectraAnalysis.spectrum_tools as spec_tools
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Union, Optional, Iterable, Tuple, Callable


def chromatogram_tic(ms_data_file_path: str) -> np.ndarray:
	"""
	Calculates a total ion current chromatogram from an MS data file

	:param ms_data_file_path: Path of the MS data file to read and analyze
	:return: A calculated TIC chromatogram (as numpy array)
	"""
	return ms_proc.process_file(ms_data_file_path, analysis_fct=spec_tools.spectrum_intensity_chromatogram)


def chromatogram_extracted_ion_current(ms_data_file_path: str, min_mz: float, max_mz: float) -> np.ndarray:
	"""
	Calculates an extracted ion current (EIC) chromatogram from an MS data file. EIC means that the ion current is
	calculated for a defined m/z range

	:param ms_data_file_path: The path of the MS data file to read and analyze
	:param min_mz: Minimum m/z value of the m/z range to consider
	:param max_mz: Maximum m/z value of the m/z range to consider
	:return: A calculated EIC chromatogram (as numpy array)
	"""

	file_structure = ms_proc.file_mz_structure(ms_data_file_path)

	if file_structure['uniform_file']:
		mz = ms_proc.process_file(ms_data_file_path, analysis_fct=spec_tools.spectrum_mz, identifiers=[1])[0]
		index_min_mz = np.searchsorted(mz, min_mz)
		index_max_mz = np.searchsorted(mz, max_mz)

		def spectrum_eic_chromatogram(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:
			return scan_time, np.sum(intens[index_min_mz:index_max_mz]), identifier

		return ms_proc.process_file(ms_data_file_path, analysis_fct=spectrum_eic_chromatogram)
	else:
		raise ValueError('Extracted ion chromatograms currently only implemented for uniform m/z files')


def save_chromatogram(chromatogram_file_path: str, chromatogram: np.ndarray) -> None:
	"""
	Saves a chromatogam to a file to disk

	:param chromatogram_file_path: Basepath (without file extension) of the file to write to disk
	:param chromatogram: Chromatogram (provided as numpy array) to write to disk
	"""
	np.save(chromatogram_file_path, chromatogram)


def load_chromatogram(chromatogram_file_path: str) -> np.ndarray:
	"""
	Loads a chromatogram from a file on disk

	:param chromatogram_file_path: Basepath (without file extension) of the chromatogram file to read from disk
	:return: The read chromatogram (as numpy array)
	"""
	return np.load(chromatogram_file_path+'.npy')


def filter_chromatogram(chromatogram: np.ndarray,
                        indices: Optional[Iterable]=None,
                        time_range: Optional[Tuple[float, float]]=None,
                        filter_function: Optional[Callable]=None) -> np.ndarray:
	"""
	Filters a chromatogram (given as numpy array) according to defined conditions, which means samples are extracted
	from the chromatogram according to the provided conditions and a chromatogram array with the extracted values is
	returned

	Filtering can be performed by:

	* the numerical (0 based) index of the samples in the original chromatogram (with `indices`)
	* a scan time range (with `time_range`)
	* an arbitrary filter function (with `filter_function`)

	The filter function has the signature

	def filter_function(chroma_sample) -> bool:

	`chroma_sample` is an individual sample (a single row) of the chromatogram array. If the function returns True,
	the sample is retained

	Note: The filtering is done in serial in the order indices -> time_range -> filter_function

	:param chromatogram: Chromatogram (provided as numpy array) to filter
	:param indices: A list, tuple or array of chromatogram sample indices integers to select
	:param time_range: Tuple of the start and stop times of the time range to select samples from
	:param filter_function: An arbitrary filter function (see above)
	:return: A filtered chromatogram
	"""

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
	"""
	Plots a histogram of the samples in one or multiple chromatogram(s).

	:param input_data: Chromatogram data to plot. Can be a single chromatogram / data file name
		or a list / tuple of chromatograms / data file names. If data file names are provided, all samples in the
		data file are considered
	:param bins: (Optional) Bins of the histrogram (similar to hist function in matplotlib).
		If an int is provided, the data range is segmented in `bins` equidistant bins, if an iterable, list or array
		is provided, that defines the boundaries of the bins
	:param figsize: (Optional) Size of the figure, given as (with, height) tuple
	:param intensity_label: (Optiona) Label for the intensity axis
	:param labels: (Optional) Tuple of labels of the individual data sets for the plot legend
	:param indices: (Optional) Sample indices to consider for the histogram. If None all samples are considered.
		Note that the same indices are extracted from *all* provided chromatograms
	:param time_range: (Optional) Scan time range to consider. If None all samples are considered
	:param analysis_fct: (Optional) A custom data analysis function to generate intensity values from a mass spectrum.
		The default function is the total ion current (TIC) of the spectra.
	:param show_chromatogram: (Optional) If True an additional chromatogram line plot is generated
	:param title: (Optional) Title of the plot
	"""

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

		data_for_histogram = chromatogram[:, 1]

		axs[0].hist(data_for_histogram, bins=bins, label=label)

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

	return axs, fig


def plot_chromatogram(input_data,
                      figsize=(10, 5), plot_mode='lin', plot_backend='matplotlib', intensity_label='Total Intensity', labels=None, title=None,
                      indices=None, time_range=None):
	"""
	Plots the samples in one or multiple chromatogram(s) as line plot.

	:param input_data: Chromatogram data to plot (as numpy array). Can be a single chromatogram / data file name
		or a list / tuple of chromatograms / data file names. If data file names are provided, all samples in the
		data file are considered
	:param figsize: (Optional) Size of the figure, given as (with, height) tuple
	:param plot_mode: (Optional): 'lin' for linear intensity axis, 'log' for logarithmic intensity axis
	:param plot_backend: (Optional) Plotting backend to use. Options are: 'matplotlib' and 'plotly'
	:param intensity_label: (Optiona) Label for the intensity axis
	:param labels: (Optional) Tuple of labels of the individual data sets for the plot legend
	:param title: (Optional) Title of the plot
	:param indices: (Optional) Sample indices to consider for the histogram. If None all samples are considered.
		Note that the same indices are extracted from *all* provided chromatograms
	:param time_range: (Optional) Scan time range to consider. If None all samples are considered
	"""
	if type(input_data) is not list:
		input_data = [input_data]

	if plot_backend == 'plotly':
		return _plot_chromatgram_plotly(input_data, figsize, plot_mode, intensity_label, labels, title, indices, time_range)
	elif plot_backend == 'matplotlib':
		return _plot_chromatgram_matplotlib(input_data, figsize, plot_mode, intensity_label, labels, title, indices, time_range)
	else:
		raise ValueError('Illegal plot backend, only matplotlib and plotly are supported')


def _plot_chromatgram_matplotlib(input_data, figsize, plot_mode, intensity_label, labels, title, indices, time_range):
	fig, ax = plt.subplots(1, 1, figsize=figsize)

	if plot_mode == 'lin':
		plot_fct = ax.plot
	elif plot_mode == 'log':
		plot_fct = ax.semilogy
	else:
		raise ValueError('Illegal plot plot_backend, only lin and log are supported')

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

	return ax, fig

def _plot_chromatgram_plotly(input_data, figsize, plot_mode, intensity_label, labels, title, indices, time_range):
	chroma_plot = go.Figure(
		layout={"xaxis": {"title": "Sample Time"}, "yaxis": {"title": intensity_label}, "title": title,
		        'width': figsize[0]*100, 'height': figsize[1]*100}
	)

	#if plot_backend == 'lin':
	#	plot_fct = ax.plot
	#elif plot_backend == 'log':
	#	plot_fct = ax.semilogy
	#else:
	#	raise ValueError('Illegal plot plot_backend, only lin and log are supported')

	for i, dat in enumerate(input_data):
		chromatogram = filter_chromatogram(dat, indices=indices, time_range=time_range)

		df = pd.DataFrame({'time':chromatogram[:,0], 'intensity':chromatogram[:,1]})

		if labels:
			label = labels[i]
		else:
			label = f'Chromatogram {i}'
		chroma_plot.add_trace(go.Scatter(x=df['time'], y=df['intensity'], name=label))

	return chroma_plot