"""
Low level mass spectra processing
"""

import pymzml
import numpy as np


def spectrum_total_sum(mz, intens, index):
	return np.sum(intens)


def process_mzml(mzml_file_path, analysis_fct=spectrum_total_sum):
	result = []
	with pymzml.run.Reader(mzml_file_path) as mzml_data:
		index = 0
		for spectrum_mzml in mzml_data:
			mz = spectrum_mzml.mz
			intens = spectrum_mzml.i

			result.append(analysis_fct(mz, intens, index))
			index += 1
			if index % 5000 == 0:
				print(index)

	return result
