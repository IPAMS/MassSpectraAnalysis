"""
High level mass spectrum analysis
"""

import MassSpectraAnalysis.ms_basic_processing as ms_proc
import numpy as np
import matplotlib.pyplot as plt


def sum_mass_spectrum(mzml_file_path, selected_spectra_ids, figsize=(10, 5), normalized=False):
	summed_mass_spectrum = calculate_summed_mass_spectrum(mzml_file_path, selected_spectra_ids)
	plot_mass_spectrum(summed_mass_spectrum, figsize=figsize, normalized=normalized)


def calculate_summed_mass_spectrum(mzml_file_path, selected_spectra_ids):
	mz = ms_proc.process_mzml(mzml_file_path, analysis_fct=ms_proc.spectrum_mz, indices=[1])[0]
	intensities = ms_proc.process_mzml(mzml_file_path, analysis_fct=ms_proc.spectrum_intensities,
	                                   indices=selected_spectra_ids)

	summed_intensities = np.sum(intensities, axis=0)
	return {'mz': mz, 'intens': summed_intensities}


def plot_mass_spectrum(mass_spectrum, plot_mode='matplotlib', figsize=(10, 5), normalized=False):
	if normalized:
		intens_normalized = mass_spectrum['intens'] / np.max(mass_spectrum['intens'])
	if plot_mode == 'matplotlib':
		plt.figure(figsize=figsize)
		if normalized:
			plt.plot(mass_spectrum['mz'], intens_normalized)
		else:
			plt.plot(mass_spectrum['mz'], mass_spectrum['intens'])
		plt.xlabel('m/z')
		plt.ylabel('Intensity (arb. units)')

	else:
		raise ValueError('currently only matplotlib plotting is implemented')
