"""
Low level mass spectra processing
"""

import pymzml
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


def process_mzml(mzml_file_path, analysis_fct=spectrum_total_sum, indices=None, time_range=None, return_numpy=True):
	"""
	Processes spectra in a mzml file with an arbitrary analysis function

	Spectrum analysis functions are functions which take a mass spectrum and transforms the spectrum into a result value.
	The result value can be either a scalar or a vector of, mostly numeric,  values. Analysis functions have the
	following signature:

	mz: np.ndarray, intens: np.ndarray, scan_time: tuple, id: int

	with
	  + mz, the m/z axis
	  + intens, the intensities for individual m/z values
	  + scan_time, a tuple with the acquisition / scan time of the spectrum and a unit identifier
	  + id, the running id of the spectrum


	:param mzml_file_path: Path of the mzml file to process
	:param analysis_fct: An arbitrary analysis function which transforms a mass spectrum to a result value (see above)
	:param indices: Optional array of spectrum indices to process. A subset of spectra can be selected for analysis by
		specifying them with their indices. If None, all spectra in the mzml files are processed
	:param time_range: Scan / Acquisition time range to process: Tuple with (start time, stop time)
	:return: Numpy array with the
	"""
	result = []
	with pymzml.run.Reader(mzml_file_path) as mzml_data:

		running_index = 0
		if indices is None:
			for spectrum_mzml in mzml_data:
				if (time_range is None) or (time_range[0] <= spectrum_mzml.scan_time[0] <= time_range[1]):
					running_index = __process_single_spectrum(spectrum_mzml, result, analysis_fct, running_index)
		else:
			for index in indices:
				spectrum_mzml = mzml_data[index]
				if (time_range is None) or (time_range[0] <= spectrum_mzml.scan_time[0] <= time_range[1]):
					running_index = __process_single_spectrum(spectrum_mzml, result, analysis_fct, running_index)

	if return_numpy:
		return np.array(result)
	else:
		return(result)


def __process_single_spectrum(spectrum_mzml, result, analysis_fct, running_index):
	result.append(
		analysis_fct(
			spectrum_mzml.mz,
			spectrum_mzml.i,
			spectrum_mzml.scan_time,
			spectrum_mzml.ID)
	)

	running_index += 1
	if running_index % 5000 == 0:
		print(running_index)

	return running_index


def process_hdf5(hdf5_file_path, analysis_fct=spectrum_total_sum, indices=None, time_range=None):
	pass

# def histogram(entweder spectrum oder chromatogram):
