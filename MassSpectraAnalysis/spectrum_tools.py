"""
Collection of mass spectrum analysis and similar mass spectrum related functions
"""
import numpy as np
import sortednp as snp
from functools import reduce
from typing import List

# mass spectrum transformation functions:


def fill_zero_samples():
    pass


def union_mz(spectra_mz: List[np.ndarray]) -> np.ndarray:
    """
    Calculates the union of a list of m/z vectors primarily to get the full m/z vector for a list of mass
    spectra with zero samples stripped out.

    Uses sortednp merge function to speed up the union calculation

    :param spectra_mz: List of m/z vectors (numpy arrays)
    :return: Numpy array with the union of the m/z vectors
    """

    return reduce(lambda x, y: snp.merge(x, y, duplicates=snp.DROP), spectra_mz)

# mass spectrum analysis functions:


def spectrum_total_sum(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> float:
    """
    Calculates the total sum in a spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Scan Time for the individual spectrum
    :param identifier: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return np.sum(intens)


def spectrum_intensity_chromatogram(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:
    """
    Calculates an total intensity chromatogram sample for the given spectrum: Total intensity paired with scan time
    and identifier of the spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Scan Time for the individual spectrum
    :param identifier: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return scan_time, np.sum(intens), identifier


def spectrum_mz(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> np.ndarray:
    """
    Returns the m/z vector of the processed spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Scan Time for the individual spectrum
    :param identifier: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return mz


def spectrum_scan_time_and_intensities(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:
    """
    Returns a tuple of the scan time and the intensity values

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Scan Time for the individual spectrum
    :param identifier: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return scan_time, intens


def spectrum_scan_time_and_identifier(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:
    """
    Returns the scan time and identifier of a spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Scan Time for the individual spectrum
    :param identifier: Identifier (ID) of the spectrum
    :return: Tuple of scan time identifier, the intenstiy and mz vectors of the spectrum
    """
    return scan_time, identifier



def spectrum_intensities(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:
    """
    Returns the intensity values of a spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Scan Time for the individual spectrum
    :param identifier: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return intens


def spectrum_intensities_with_metadata(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:
    """
    Returns the intensity values of a spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Scan Time for the individual spectrum
    :param identifier: Identifier (ID) of the spectrum
    :return: Tuple of scan time identifier, the intenstiy and mz vectors of the spectrum
    """
    return scan_time, identifier, intens, mz
