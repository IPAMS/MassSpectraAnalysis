"""
Low level mass spectra processing
"""

import pymzml
import numpy as np
import h5py
import sortednp as snp
from functools import reduce
import MassSpectraAnalysis.hdf5 as ms_hdf5
import MassSpectraAnalysis.spectrum_tools as spec_tools
import MassSpectraAnalysis.mzml as ms_mzml
from typing import Optional, Callable, Iterable


def file_mz_structure(file_path):
    """
    FIXME
    :param file_path:
    :return:
    """
    if ".hdf5" in file_path or ".h5" in file_path:
        file_structure = ms_hdf5.hdf5_file_structure(file_path)
        return file_structure
    elif ".mzML" in file_path:
        return {'uniform_file': False, 'union_mz': None}
    else:
        raise Exception("No appropriate file is supplied. .hdf5 / .h5 or .mzML required.")

def process_file(file_path: str, analysis_fct: Optional[Callable]=None, identifiers: Optional[Iterable]=None,
                 time_range: Optional[tuple]=None, return_numpy: bool=True, vendor_format=None) -> np.ndarray:
    """
    Processes mass spectra from in a file with mass spectrometric data (MZML or MassSpectraAnalysis styled HDF5 files)
    with an arbitrary analysis function.

    Spectrum analysis functions are functions which take a mass spectrum and transforms the spectrum into a result value.
    The result value can be either a scalar or a vector of, mostly numeric, values. Analysis functions have the
    following signature:

    mz: np.ndarray, intens: np.ndarray, scan_time: tuple, identifier: int

    with

      + mz, the m/z axis
      + intens, the intensities for individual m/z values
      + scan_time, a tuple with the acquisition / scan time of the spectrum and a unit identifier
      + identifier, the running identifier of the spectrum

    :param file_path: Path of the MS data file to process
    :param analysis_fct: An analysis function, transforming an individual mass spectrum to a result data set
    :param itentifiers: Optional array of spectrum identifiers to process. A subset of spectra can be selected for analysis by
        specifying them with their identifiers. If None, all spectra in the mzml files are processed
    :param time_range: Optional Acquisition time range to process: Tuple with (start time, stop time)
    :param return_numpy: If True a numpy array with the result data is returned, if False a generic python list
        with the result data is returned
    :return: Numpy array or list with result data
    """
    if analysis_fct is None:
        print("No analysis function supplied. Setting default.")
        analysis_fct = spec_tools.spectrum_total_sum

    if ".hdf5" in file_path or ".h5" in file_path:
        data = ms_hdf5.process_hdf5(file_path, analysis_fct, identifiers, time_range, return_numpy)
        return data
    elif ".mzML" in file_path:
        data = ms_mzml.process_mzml(file_path, analysis_fct, identifiers, time_range, return_numpy, vendor_format=vendor_format)
        return data
    else:
        raise Exception("No appropriate file is supplied. .hdf5 / .h5 or .mzML required.")


def save_spectra_hdf5(mzml_file_path: str, hdf5_file_path: str,
                      mz_dtype=np.double, intens_dype=np.double,
                      mode: Optional[str]='variable_mz', compression: Optional[str]='gzip'):
    """
    Saves the content of an mzml file in a HDF5 file (in "MassSpectraAnalysis" format).

    The HDF5 file can either have variable m/z vectors for every spectrum ('variable_mz' mode), which
    potentially is a huge runtime and file size increase or a uniform m/z vector for the whole file can be
    written ('uniform_mz') which is faster and produces smaller files.

    Also, the datatypes for the m/z vector and the intensity vector can optionally be set (to optimize file storage
    sizes)

    The data can also be compressed in the HDF5 file, valid compression schemes are: 'gzip‘, ‘lzf‘ or ``None``.

    :param mzml_file_path: Path of the original MZML file
    :param hdf5_file_path: Path of the HDF5 to write the contents to
    :param mz_dtype: Datatype for m/z value axis
    :param intens_dype: Datatype for intensity axis
    :param mode: Variable or uniform m/z mode, 'variable_mz' for variable m/z (Default) or 'uniform_mz'
    :param compression: Compression scheme identifier, if ``None`` no compression is used
    """

    ### TODO: change to streaming logic...
    with h5py.File(hdf5_file_path, "w") as h5f:

        hdf5_index = 0
        spectra_group = h5f.create_group('spectra')
        union_mz = None

        def transform_fct_variable_mz(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:

            nonlocal hdf5_index
            nonlocal spectra_group
            nonlocal compression
            nonlocal union_mz

            if union_mz is None:
                union_mz = mz
            else:
                union_mz = snp.merge(union_mz, mz, duplicates=snp.DROP)

            spectrum_group = spectra_group.create_group(str(hdf5_index))
            spectrum_group.attrs['id'] = identifier
            hdf5_index += 1

            spectrum_group.create_dataset('intensity', data=intens, dtype=intens_dype, compression=compression)
            spectrum_group.create_dataset('mz', data=mz, dtype=mz_dtype, compression=compression)

            if scan_time is None:
                scan_time = 0.0

            return len(mz), scan_time

        def transform_fct_uniform_mz(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:

            nonlocal intens_dype
            nonlocal hdf5_index
            nonlocal spectra_group
            nonlocal compression
            nonlocal union_mz

            # just take the first m/z vector as uniform vector:
            if union_mz is None:
                union_mz = mz
            else:
                if len(mz) != len(union_mz):
                    raise ValueError('m/z vector length in individual spectrum differs from uniform m/z vector in uniform m/z export mode')

            spectrum_group = spectra_group.create_group(str(hdf5_index))
            spectrum_group.attrs['id'] = identifier
            hdf5_index += 1

            spectrum_group.create_dataset('intensity', data=intens, compression=compression, dtype=intens_dype)

            if scan_time is None:
                scan_time = 0.0

            return len(mz), scan_time

        if mode == 'variable_mz':
            transform_fct = transform_fct_variable_mz
            h5f.attrs['uniform_spectra'] = False
        elif mode == 'uniform_mz':
            transform_fct = transform_fct_uniform_mz
            h5f.attrs['uniform_spectra'] = True

        spectra_meta_data = process_file(mzml_file_path, analysis_fct=transform_fct, return_numpy=False)
        scan_times = [sp_md[1] for sp_md in spectra_meta_data]

        # write additional hdf5 parameter:
        h5f.create_dataset('union_mz', data=union_mz, dtype=mz_dtype)
        h5f.create_dataset("scan times", data=scan_times)


def old_save_spectra():

    spectra = process_file(mzml_file_path, analysis_fct=spec_tools.spectrum_intensities_with_metadata,
                           return_numpy=False)
    scan_times = [sp[0] for sp in spectra]
    ids = [sp[1] for sp in spectra]
    intens = [sp[2] for sp in spectra]
    mzs = [sp[3] for sp in spectra]
    spectrum_lengths = np.unique([len(mz) for mz in mzs])

    # assume that if all spectra have the same length, their mz vector is also the same
    uniform_spectra = len(spectrum_lengths) == 1

    with h5py.File(hdf5_file_path, "w") as h5f:
        if uniform_spectra:
            h5f.attrs['uniform_spectra'] = True
            mz = mzs[0]
            h5f.create_dataset('mz', data=mz)
        else:
            h5f.attrs['uniform_spectra'] = False
            union_mz = spec_tools.union_mz(mzs)
            h5f.create_dataset('union_mz', data=union_mz)

        h5f.create_dataset("scan times", data=scan_times)
        #h5f.create_dataset("intensity", data=intens, compression="gzip")
        spectra_group = h5f.create_group('spectra')
        for i in range(len(intens)):
            spectrum_group = spectra_group.create_group(str(i))
            spectrum_group.attrs['id'] = ids[i]
            intensity_dataset = spectrum_group.create_dataset('intensity', data=intens[i], compression=compression)
            if not uniform_spectra:
                mz_dataset = spectrum_group.create_dataset('mz', data=mzs[i], compression=compression)
