"""
High level mass spectrum analysis
"""

import MassSpectraAnalysis.spectrum_tools as spec_tools
import MassSpectraAnalysis.ms_basic_processing as ms_processing
import numpy as np
import matplotlib.pyplot as plt


def sum_mass_spectrum(mzml_file_path, selected_spectra_ids=None, ax=None, figsize=(10, 5), normalized=False):
    """
    Calculates and plots a summed mass spectrum

    :param mzml_file_path: File path of the MS data file (str)
    :param selected_spectra_ids: (Optinal) List or range of spectrum identifiers to consider (if None all spectra in
        the data file are summed)
    :param ax: (Optional) A matplotlib axis object to plot into (used to allow overlaying multiple mass spectra in one
        plot)
    :param figsize: (Optional) Figure size, given as (width, height )tuple
    :param normalized: If True, the intensity axis is normalized to the highest intensity in the spectrum
    """
    summed_mass_spectrum = calculate_summed_mass_spectrum(mzml_file_path, selected_spectra_ids)
    plot_mass_spectrum(summed_mass_spectrum, figsize=figsize, ax=ax, normalized=normalized)


def calculate_summed_mass_spectrum(mzml_file_path, selected_spectra_ids=None):
    """
    Calculates a summed mass spectrum from a MS data file

    :param mzml_file_path: The path of the MS data file to plot (str)
    :param selected_spectra_ids: List or range of spectrum indices to sum (iterable), if None all spectra are considered
    :return: Summed mass spectrum as dictionary with the m/z vector as `mz` and the summed intensities as 'intens'
    """
    mz = ms_processing.process_file(mzml_file_path, analysis_fct=spec_tools.spectrum_mz, identifiers=[1])[0]
    intensities = ms_processing.process_file(mzml_file_path, analysis_fct=spec_tools.spectrum_intensities,
                                             identifiers=selected_spectra_ids)

    summed_intensities = np.sum(intensities, axis=0)
    return {'mz': mz, 'intens': summed_intensities}


def plot_mass_spectrum(mass_spectrum, plot_mode='matplotlib', figsize=(10, 5), ax=None, normalized=False):
    """
    Plots a mass spectrum, given as dictionary of the form {'mz': m/z vector, 'intens': intensity vector}

    :param mass_spectrum: Mass spectrum to plot (dict)
    :param plot_mode: (Optional )Plotting backend / plot type to use (str), currently only 'matplotlib' is supported
    :param figsize: (Optional) Figure size, given as (width, height )tuple
    :param ax: (Optional) A matplotlib axis object to plot into (used to allow overlaying multiple mass spectra in one
        plot)
    :param normalized: If True, the intensity axis is normalized to the highest intensity in the spectrum
    """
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
