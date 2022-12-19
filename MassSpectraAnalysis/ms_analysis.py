"""
High level mass spectrum analysis
"""

import MassSpectraAnalysis.spectrum_tools as spec_tools
import MassSpectraAnalysis.ms_basic_processing as ms_processing
import numpy as np
import matplotlib.pyplot as plt


def sum_mass_spectrum(mzml_file_path, selected_spectra_ids=None, ax=None, figsize=(10, 5), normalized=False):
    summed_mass_spectrum = calculate_summed_mass_spectrum(mzml_file_path, selected_spectra_ids)
    plot_mass_spectrum(summed_mass_spectrum, figsize=figsize, ax=ax, normalized=normalized)


def calculate_summed_mass_spectrum(mzml_file_path, selected_spectra_ids=None):
    mz = ms_processing.process_file(mzml_file_path, analysis_fct=spec_tools.spectrum_mz, identifiers=[1])[0]
    intensities = ms_processing.process_file(mzml_file_path, analysis_fct=spec_tools.spectrum_intensities,
                                             identifiers=selected_spectra_ids)

    summed_intensities = np.sum(intensities, axis=0)
    return {'mz': mz, 'intens': summed_intensities}


def plot_mass_spectrum(mass_spectrum, plot_mode='matplotlib', figsize=(10, 5), ax=None, normalized=False):
    if normalized:
        intens_normalized = mass_spectrum['intens'] / np.max(mass_spectrum['intens'])
    if plot_mode == 'matplotlib':
        if not ax:
            fig, ax = plt.subplots(1,1, figsize=figsize)

        if normalized:
            ax.plot(mass_spectrum['mz'], intens_normalized)
        else:
            ax.plot(mass_spectrum['mz'], mass_spectrum['intens'])
        ax.set_xlabel('m/z')
        ax.set_ylabel('Intensity (arb. units)')

    else:
        raise ValueError('currently only matplotlib plotting is implemented')
