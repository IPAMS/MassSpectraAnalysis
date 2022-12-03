"""
Low level mass spectra processing
"""

import pymzml
import numpy as np


def spectrum_total_sum(mz: np.ndarray, intens: np.ndarray, scan_time: tuple, index: int) -> float:
	"""
	Calculates the total sum in a spectrum

	:param mz: Samples on m/z axis
	:param intens: Intensities for the individual m/z values
	:param scan_time: Aquisition / Scan Time for the indvidual spectrum (tuple with scan time and unit identifier)
	:param index: Running index of the spectrum
	:return: Total sum of all intensities in the spectrum
	"""
	return np.sum(intens)


def spectrum_intensity_chromatogram(mz: np.ndarray, intens: np.ndarray, scan_time: tuple, index: int) -> tuple:
	"""
	Calculates an total intensity chromatogram sample for the given spectrum: Total intensity paired with scan time
	of the spectrum

	:param mz: Samples on m/z axis
	:param intens: Intensities for the individual m/z values
	:param scan_time: Aquisition / Scan Time for the indvidual spectrum (tuple with scan time and unit identifier)
	:param index: Running index of the spectrum
	:return: Tuple of scan time and total sum of all intensities in the spectrum
	"""
	return scan_time[0], np.sum(intens)


def process_mzml(mzml_file_path, analysis_fct=spectrum_total_sum):
	"""
	Processes spectra in a mzml file with an arbitrary analysis function

	Spectrum analysis functions are functions which take a mass spectrum and transforms the spectrum into a result value.
	The result value can be either a scalar or a vector of, mostly numeric,  values. Analysis functions have the
	following signature:

	mz: np.ndarray, intens: np.ndarray, scan_time: tuple, index: int

	with
	  + mz, the m/z axis
	  + intens, the intensities for individual m/z values
	  + scan_time, a tuple with the acquisition / scan time of the spectrum and a unit identifier
	  + index, the running index of the spectrum


	:param mzml_file_path: Path of the mzml file to process
	:param analysis_fct: An arbitrary analysis function which transforms a mass spectrum to a result value (see above)
	:return: Numpy array with the
	"""
	result = []
	with pymzml.run.Reader(mzml_file_path) as mzml_data:
		index = 0
		for spectrum_mzml in mzml_data:

			result.append(
				analysis_fct(
					spectrum_mzml.mz,
					spectrum_mzml.i,
					spectrum_mzml.scan_time,
					index)
			)

			index += 1
			if index % 5000 == 0:
				print(index)

	return np.array(result)


# def histogram(entweder spectrum oder chromatogram):
