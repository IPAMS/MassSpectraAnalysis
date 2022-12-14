"""
Low level mass spectra processing
"""

import pymzml
import numpy as np
import h5py
import MassSpectraAnalysis.hdf5 as ms_hdf5
import MassSpectraAnalysis.spectrum_tools as spec_tools
import MassSpectraAnalysis.mzml as ms_mzml


def process_file(file_path, analysis_fct=None, identifiers=None, time_range=None, return_numpy=True):
    if analysis_fct is None:
        print("No analysis function supplied. Setting default.")
        analysis_fct = spec_tools.spectrum_total_sum

    if ".hdf5" in file_path or ".h5" in file_path:
        data = ms_hdf5.process_hdf5(file_path, analysis_fct, identifiers, time_range, return_numpy)
        return data
    elif ".mzML" in file_path:
        data = ms_mzml.process_mzml(file_path, analysis_fct, identifiers, time_range, return_numpy)
        return data
    else:
        raise Exception("No appropriate file is supplied. .hdf5 / .h5 or .mzML required.")


def save_spectra_hdf5(mzml_file_path, hdf5_file_path, compression='gzip'):
    """

    valid compression schemes: gzip, lzf, None

    :param mzml_file_path:
    :param hdf5_file_path:
    :param compression:
    :return:
    """
    mz = process_file(mzml_file_path, analysis_fct=spec_tools.spectrum_mz, identifiers=[1])[0]
    spectra = process_file(mzml_file_path, analysis_fct=spec_tools.spectrum_intensities_with_metadata,
                           return_numpy=False)
    scan_times = [sp[0] for sp in spectra]
    ids = [sp[1] for sp in spectra]
    intens = [sp[2] for sp in spectra]

    with h5py.File(hdf5_file_path, "w") as h5f:
        h5f.create_dataset('mz', data=mz)
        h5f.create_dataset("scan times", data=scan_times)
        #h5f.create_dataset("intensity", data=intens, compression="gzip")
        spectra_group = h5f.create_group('spectra')
        for i, spectrum in enumerate(intens):
            spectrum_dataset = spectra_group.create_dataset(str(i), data=spectrum, compression=compression)
            spectrum_dataset.attrs['id'] = ids[i]



