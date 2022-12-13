"""
Collection of mass spectrum analysis functions
"""

import numpy as np


def spectrum_total_sum(mz: np.ndarray, intens: np.ndarray, scan_time: tuple, id: int) -> float:
    """
    Calculates the total sum in a spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Aquisition / Scan Time for the indvidual spectrum (tuple with scan time and unit identifier)
    :param id: Identifier (ID) of the spectrum
    :return: Total sum of all intensities in the spectrum
    """
    return np.sum(intens)


def spectrum_intensity_chromatogram(mz: np.ndarray, intens: np.ndarray, scan_time: tuple, id: int) -> tuple:
    """
    Calculates an total intensity chromatogram sample for the given spectrum: Total intensity paired with scan time
    and id of the spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Aquisition / Scan Time for the indvidual spectrum (tuple with scan time and unit identifier)
    :param id: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return scan_time[0], np.sum(intens), id


def spectrum_mz(mz: np.ndarray, intens: np.ndarray, scan_time: tuple, id: int) -> np.ndarray:
    """
    Returns the m/z vector of the processed spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Aquisition / Scan Time for the indvidual spectrum (tuple with scan time and unit identifier)
    :param id: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return mz


def spectrum_scan_time_and_intensities(mz: np.ndarray, intens: np.ndarray, scan_time: tuple, id: int) -> tuple:
    """
    Returns a tuple of the scan time and the intensity values

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Aquisition / Scan Time for the indvidual spectrum (tuple with scan time and unit identifier)
    :param id: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return scan_time[0], intens


def spectrum_intensities(mz: np.ndarray, intens: np.ndarray, scan_time: tuple, id: int) -> tuple:
    """
    Returns the intensity values of a spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Aquisition / Scan Time for the indvidual spectrum (tuple with scan time and unit identifier)
    :param id: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return intens


def spectrum_intensities_with_metadata(mz: np.ndarray, intens: np.ndarray, scan_time: tuple, id: int) -> tuple:
    """
    Returns the intensity values of a spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Aquisition / Scan Time for the indvidual spectrum (tuple with scan time and unit identifier)
    :param id: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return scan_time[0], id, intens


