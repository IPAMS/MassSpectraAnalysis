"""
Currently: Experimental / work in progress data analysis stauff, currently parallel structure to the stuff in ms_analysis.py
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
import pymzml
import random
from MassSpectraAnalysis.data_types import Measurement, Spectrum
from MassSpectraAnalysis.spectrum_tools import spectrum_total_sum

export_dpi=150

def plot_chromatogram(meas, time_range='all', analysis_fct=spectrum_total_sum,
                      xlabel = 'time (s)', ylabel='total ion current',
                      plot_mode='matplotlib', title='Chromatogram',
                      figsize=(12, 6), export_fn=None):

    if time_range != 'all':
        range_indices = (meas.get_spectrum_index(time_range[0]), meas.get_spectrum_index(time_range[1]))
    else:
        range_indices = (0, len(meas))

    chromatogram_values = np.array(
        [analysis_fct(spec.mz, spec.intensity, spec.scan_time, spec.identifier) for spec in
            meas[range_indices[0]:range_indices[1]]])

    if plot_mode == 'matplotlib':

        plt.figure(figsize=figsize)
        plt.plot(meas.scan_times[range_indices[0]:range_indices[1]], chromatogram_values)
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        plt.title(title)
        if export_fn:
            plt.savefig(export_fn, dpi=export_dpi)


    elif plot_mode == 'plotly':
        df = pd.DataFrame(
            {'time': meas.scan_times[range_indices[0]:range_indices[1]],
             ylabel: chromatogram_values
             })

        chrom_plot = px.line(
            df,
            x='time',
            y=ylabel,
            title=title, width=1000, height=600)

        chrom_plot.update_layout(
            xaxis_title=xlabel,
            yaxis_title=ylabel
        )

        chrom_plot.show()


def plot_mass_spectrum(measurements_to_plot, mz_range='all', plot_mode='matplotlib', mode='sum',
                       title='Summed Mass Spectrum', figsize=(12, 5), export_fn=None, normalized=False):
    measurements_mz = []
    measurements_intensities_to_plot = []
    number_of_measurements = len(measurements_to_plot)

    for m in measurements_to_plot:
        measurement = m[0]

        # check if all spectra have the same m/z:
        meas_mz = np.array([spectrum.mz for spectrum in measurement])
        if meas_mz.dtype == object:
            raise ValueError('m/z vector length not homogenous along the spectra of the measurement')
        mz_unique = np.unique(meas_mz, axis=0)
        if np.shape(mz_unique)[0] != 1:
            raise (ValueError("m/z vector is ambiguous along the spectra of the measurement"))
        else:
            mz_unique = mz_unique[0]

        # calculate intensities to plot from raw intensities
        raw_intensities = np.vstack(np.array([spectrum.intensity for spectrum in measurement]))

        if mode == 'average':
            intensities = np.mean(raw_intensities, axis=0)
        elif mode == 'sum':
            intensities = np.sum(raw_intensities, axis=0)
        else:
            ValueError('Illegal analysis vendor')

        if normalized:
            intensities = intensities / np.max(intensities)

        if mz_range != 'all':
            mz_start = np.searchsorted(mz_unique, mz_range[0])
            mz_stop = np.searchsorted(mz_unique, mz_range[1])

            intensities = intensities[mz_start:mz_stop]
            mz_unique = mz_unique[mz_start:mz_stop]

        measurements_mz.append(mz_unique)
        measurements_intensities_to_plot.append(intensities)

    if plot_mode == 'matplotlib':

        plt.figure(figsize=figsize)

        for i in range(number_of_measurements):
            plt.plot(measurements_mz[i], measurements_intensities_to_plot[i], label=measurements_to_plot[i][1])
        plt.xlabel('m/z')
        plt.ylabel('intensity (arb. units)')
        plt.legend()
        plt.title(title)

        if export_fn:
            plt.savefig(export_fn, dpi=export_dpi)


    elif plot_mode == 'plotly':
        data_objects = [go.Scatter(x=measurements_mz[i], y=measurements_intensities_to_plot[i],
                                   name=measurements_to_plot[i][1]) for i in range(number_of_measurements)]

        mz_plot = go.Figure(
            data=data_objects,
            layout={"xaxis": {"title": "mz"}, "yaxis": {"title": "intensity (arb. units)"}, "title": title,
                    'height': 500},
        )

        mz_plot.show()