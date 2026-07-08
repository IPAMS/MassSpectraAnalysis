"""
High level mass spectrum analysis
"""

import MassSpectraAnalysis.spectrum_tools as spec_tools
import MassSpectraAnalysis.ms_basic_processing as ms_processing
import MassSpectraAnalysis.hdf5 as ms_hdf5
import MassSpectraAnalysis.performance_native as performance_native
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import pandas as pd
import warnings
#from numba import jit, njit


def sum_mass_spectrum(file_path, selected_spectra_ids=None, time_range=None,
                      ax=None, plot_backend='matplotlib', figsize=(10, 5), normalized=False):
    """
    Calculates and plots a summed mass spectrum

    :param file_path: File path of the MS data file (str)
    :param selected_spectra_ids: (Optinal) List or range of spectrum identifiers to consider (if None all spectra in
        the data file are summed)
    :param time_range: (Optional) Scan time range to sum the mass spectrum for. Note: Currently it is not possible
        to select spectrum ids with selected_spectra_ids and use time_range simultaneously
    :param ax: (Optional) A matplotlib axis object to plot into (used to allow overlaying multiple mass spectra in one
        plot)
    :param plot_backend: (Optional )Plotting backend / plot type to use (str), current options are 'matplotlib' and 'plotly'
    :param figsize: (Optional) Figure size, given as (width, height )tuple
    :param normalized: If True, the intensity axis is normalized to the highest intensity in the spectrum
    :param vendor: Dataprovider / Vendor format, can be 'Bruker' or 'Sciex'
    """

    if not (".hdf5" in file_path or ".h5" in file_path):
        raise ValueError('Data file for mass spectrum summation is not in HDF5 format')

    if time_range is not None:
        if selected_spectra_ids is not None:
            raise ValueError('Time range and direct selection of spectrum IDs is not possible currently')

        scan_times = ms_processing.process_file(file_path,
                                                analysis_fct=spec_tools.spectrum_scan_time_and_identifier,
                                                return_numpy=True)
        time_selected_indices = np.where(np.logical_and(
            time_range[0] <= scan_times[:, 0],
            scan_times[:, 0] <= time_range[1]))[0]
        time_selected_ids = scan_times[time_selected_indices, 1].astype(int)
        summed_mass_spectrum = calculate_summed_mass_spectrum(file_path, selected_spectra_ids=time_selected_ids)
    else:
        summed_mass_spectrum = calculate_summed_mass_spectrum(file_path, selected_spectra_ids)

    if summed_mass_spectrum['intens'] is None:
        raise ValueError("Summed mass spectrum is empty")

    return [
        plot_mass_spectrum(summed_mass_spectrum, figsize=figsize, ax=ax, normalized=normalized, plot_backend=plot_backend),
        summed_mass_spectrum ]


def calculate_summed_mass_spectrum(file_path, selected_spectra_ids=None, summation_method='native'):
    """
    Calculates a summed mass spectrum from a HDF5 MS data file

    :param file_path: The path of the HDF5 MS data file to plot (str)
    :param selected_spectra_ids: List or range of spectrum indices to sum (iterable), if None all spectra are considered
    :param summation_method: Summation method to use, currently 'native' (default), 'simple' and 'full' are supported,
        'native' uses a C++ module for faster summation
    :return: Summed mass spectrum as dictionary with the m/z vector as `mz` and the summed intensities as 'intens'
    """

    if not (".hdf5" in file_path or ".h5" in file_path):
        raise ValueError('Data file for mass spectrum summation is not in HDF5 format')

    uniform_file = None
    with ms_hdf5.Reader(file_path) as hdf5_file:
        uniform_file = hdf5_file.uniform_spectra_file
        union_mz = hdf5_file.union_mz()
        summed_intens = np.zeros(len(union_mz))

    def summation_fct_uniform_mz(mz_vector: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:

        nonlocal union_mz
        nonlocal summed_intens

        if union_mz is None:
            union_mz = mz_vector
            summed_intens = intens
        else:
            summed_intens += intens


    def summation_fct_non_uniform_mz_native(mz_vector: np.ndarray, intens: np.ndarray, scan_time: float,
                                     identifier: int) -> tuple:

        nonlocal union_mz
        nonlocal summed_intens
        performance_native.sum_spectrum_into_uniform_spectrum(union_mz, summed_intens, mz_vector, intens)

        return identifier

    def summation_fct_non_uniform_mz_simple(mz_vector: np.ndarray, intens: np.ndarray, scan_time: float,
                                     identifier: int) -> tuple:
        # Basic Idea:
        # iterate through spectra
        # for new spectrum:
        #   for every sample:
        #       search m/z in old m/z vector
        #       if difference smaller than tolerance:
        #           add to m/z vector

        nonlocal union_mz
        nonlocal summed_intens

        comb_vector = np.vstack([mz_vector, intens])

        def process_spectrum_element_simplified_fct(spectrum_element, epsilon=1.0e-4):
            nonlocal union_mz
            nonlocal summed_intens

            mz = spectrum_element[0]
            intensity = spectrum_element[1]

            mz_index = np.searchsorted(union_mz, mz)
            summed_intens[mz_index] += intensity

        np.apply_along_axis(process_spectrum_element_simplified_fct, 0, comb_vector)

        return identifier

    def summation_fct_non_uniform_mz(mz_vector: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:
        # Basic Idea:
        # iterate through spectra
        # for new spectrum:
        #   for every sample:
        #       search m/z in old m/z vector
        #       if difference smaller than tolerance:
        #           add to m/z vector


        nonlocal union_mz
        nonlocal summed_intens

        comb_vector = np.vstack([mz_vector, intens])

        def process_spectrum_element_fct(spectrum_element, epsilon=1.0e-5):
            nonlocal union_mz
            nonlocal summed_intens

            mz = spectrum_element[0]
            intensity = spectrum_element[1]

            mz_index = np.searchsorted(union_mz, mz)

            diff_mz_lower = np.abs(union_mz[mz_index - 1] - mz)
            if mz_index < len(union_mz):
                diff_mz_upper = union_mz[mz_index] - mz
            else:
                # edge case: we are at the end of the summed_mz vector, invalidate diff_mz_upper
                # by ensuring it to be larger than diff_mz_lower
                diff_mz_upper = diff_mz_lower + 1.0

            if diff_mz_upper < epsilon or diff_mz_lower < epsilon:
                #summate
                if diff_mz_upper < diff_mz_lower:
                    summed_intens[mz_index] += intensity
                else:
                    summed_intens[mz_index-1] += intensity
            else:
                # add new entry:
                union_mz = np.insert(union_mz, mz_index, mz)
                summed_intens = np.insert(summed_intens, mz_index, intensity)

        if union_mz is None:
            # init with uniform m/z vector from data file and zero intensities
            union_mz = mz_vector
            summed_intens = intens

        np.apply_along_axis(process_spectrum_element_fct, 0, comb_vector)

        return identifier



    if uniform_file:
        ms_hdf5.process_hdf5(file_path,
                             identifiers=selected_spectra_ids,
                             time_range=None,
                             analysis_fct=summation_fct_uniform_mz, return_numpy=False, progress_step=5000)

    else:
        if summation_method == 'native' :
            ms_hdf5.process_hdf5(file_path,
                                 identifiers=selected_spectra_ids,
                                 time_range=None,
                                 analysis_fct=summation_fct_non_uniform_mz_native, return_numpy=False, progress_step=5000)
        elif summation_method == 'simple' :
            ms_hdf5.process_hdf5(file_path,
                                 identifiers=selected_spectra_ids,
                                 time_range=None,
                                 analysis_fct=summation_fct_non_uniform_mz_simple, return_numpy=False, progress_step=5000)
        elif summation_method == 'full' :
            ms_hdf5.process_hdf5(file_path,
                                 identifiers=selected_spectra_ids,
                                 time_range=None,
                                 analysis_fct=summation_fct_non_uniform_mz, return_numpy=False, progress_step=5000)
        else:
            raise ValueError(f"Unknown summation method {summation_method}")


    return {'mz': union_mz, 'intens': summed_intens}


def buffer_func():
    if uniform_spectra:
        # unique_mz = []
        if ".hdf5" in file_path or ".h5" in file_path:
            with ms_hdf5.Reader(file_path) as hdf5_file:
                unique_mz = hdf5_file.union_mz()
                print(unique_mz)

        else:
            unique_mz = ms_processing.process_file(file_path, analysis_fct=spec_tools.spectrum_mz, identifiers=[0],
                                                   vendor_format=vendor)[0]

        intensities = ms_processing.process_file(file_path, analysis_fct=spec_tools.spectrum_intensities,
                                                 identifiers=selected_spectra_ids, vendor_format=vendor)
    else:
        spectra = ms_processing.process_file(file_path, analysis_fct=spec_tools.spectrum_intensities_with_metadata,
                                             identifiers=selected_spectra_ids, return_numpy=False, vendor_format=vendor)

        mz = [spectrum[3] for spectrum in spectra]
        unique_mz = spec_tools.union_mz(mz)

        intensities = np.zeros((len(spectra), len(unique_mz)))

        for si, spectrum in enumerate(spectra):
            indices = np.searchsorted(unique_mz, spectrum[3])
            intensities[si, indices] = spectrum[2]

    if len(intensities) == 0:
        summed_intensities = None
    else:
        summed_intensities = np.sum(intensities, axis=0)

    return {'mz': unique_mz, 'intens': summed_intensities}


def plot_mass_spectrum(mass_spectrum, plot_backend='matplotlib', figsize=(10, 5), ax=None, normalized=False):
    """
    Plots a mass spectrum, given as dictionary of the form {'mz': m/z vector, 'intens': intensity vector}

    :param mass_spectrum: Mass spectrum to plot (dict)
    :param plot_backend: (Optional )Plotting backend / plot type to use (str), currently only 'matplotlib' is supported
    :param figsize: (Optional) Figure size, given as (width, height )tuple
    :param ax: (Optional) A matplotlib axis object or plotly figure to plot into (used to allow overlaying multiple mass spectra in one
        plot)
    :param normalized: If True, the intensity axis is normalized to the highest intensity in the spectrum
    """
    return __plot_mass_spectrum(mass_spectrum['mz'], mass_spectrum['intens'], plot_backend, figsize, ax, normalized)


def __plot_mass_spectrum(mz, intensity, plot_backend='matplotlib', figsize=(10, 5), ax=None, normalized=False):

    if normalized:
        intens_normalized = intensity / np.max(intensity)
    if plot_backend == 'matplotlib':
        if not ax:
            fig, ax = plt.subplots(1, 1, figsize=figsize)

        if normalized:
            ax.plot(mz, intens_normalized)
        else:
            ax.plot(mz, intensity)
        ax.set_xlabel('m/z')
        ax.set_ylabel('Intensity (arb. units)')
        return ax

    elif plot_backend == 'plotly':
        if not ax:
            ax = go.Figure(
                layout={"xaxis": {"title": "m/z"}, "yaxis": {"title": "Intensity (arb. units)"}, 'width': figsize[0] * 100, 'height': figsize[1] * 100}
            )

        if normalized:
            df = pd.DataFrame({'mz': mz, 'intensity': intens_normalized})
        else:
            df = pd.DataFrame({'mz': mz, 'intensity': intensity})

        ax.add_trace(go.Scatter(x=df['mz'], y=df['intensity']))
        return ax

    else:
        raise ValueError('currently only matplotlib plotting is implemented')

def render_single_mass_spectrum_frames(file_path, result_basename, selected_spectra_ids=None, time_range=None,
                                       figsize=(10, 5), normalized=False, intens_lims=None, mz_lims=None):

    plot_params={
        'figsize': figsize,
        'normalized': normalized,
        'intens_lims': intens_lims,
        'mz_lims': mz_lims
    }
    def __render_frame(mz_vector: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int,
                       plt_params = plot_params):
        fig, ax = plt.subplots(figsize=figsize)
        __plot_mass_spectrum(mz_vector, intens, ax=ax, figsize=figsize)
        ax.set_xlim(mz_lims)
        ax.set_ylim(intens_lims)
        filename = result_basename+f'_{identifier:05d}.png'
        plt.savefig(filename, format='png', dpi=150)
        plt.close(fig)


    ms_processing.process_file(file_path, __render_frame, identifiers=selected_spectra_ids)