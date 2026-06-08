import unittest
import os
from datetime import datetime, timedelta
import MassSpectraAnalysis
import MassSpectraAnalysis.performance_native as performance_native
import MassSpectraAnalysis.ms_analysis as ms_analysis
import numpy as np
import numpy.testing as npt

def get_milliseconds(tick, tock):
	diff = (tock - tick) / timedelta(milliseconds=1)
	return diff

class TestNativeModule(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		sciex_base_path = os.path.join('test', 'test_data_files', 'sciex')
		cls.hdf5_sciex = os.path.join(sciex_base_path, 'RF_only_mode_CE_5.h5')

	def test_native_binding(self):
		result = performance_native.add(1, 2)
		self.assertEqual(result, 9)

	def test_native_part_of_ms_summation(self):
		array_len = 8

		uniform_mz = np.array([10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0])
		summed_intens = np.zeros(array_len)

		spec_1_mz = np.array([10.0, 11.0, 12.0, 13.0, 14.0])
		spec_1_intens = np.array([0.0, 2.0, 10.0, 0.0, 0.0])

		performance_native.process_arrays(uniform_mz, summed_intens, spec_1_mz, spec_1_intens)

		npt.assert_array_almost_equal(
			summed_intens,
			np.array([0.0, 2.0, 10.0, 0.0, 0.0, 0.0, 0.0, 0.0])
		)

		spec_2_mz = np.array([11.0, 12.0, 14.0])
		spec_2_intens = np.array([5.0, 8.0, 10.0])

		performance_native.process_arrays(uniform_mz, summed_intens, spec_2_mz, spec_2_intens)

		npt.assert_array_almost_equal(
			summed_intens,
			np.array([0.0, 7.0, 18.0, 0.0, 10.0, 0.0, 0.0, 0.0])
		)


	def test_peformance_of_ms_summation(self):
		tick = datetime.now()
		summed_spectrum_native = MassSpectraAnalysis.calculate_summed_mass_spectrum(self.hdf5_sciex, summation_method='native')
		tock = datetime.now()
		print(f'run time native: {get_milliseconds(tick, tock)} ms')

		tick = datetime.now()
		summed_spectrum_full = MassSpectraAnalysis.calculate_summed_mass_spectrum(self.hdf5_sciex, summation_method='full')
		tock = datetime.now()
		print(f'run time full: {get_milliseconds(tick, tock)} ms')

		#summed_spectrum_old = MassSpectraAnalysis.calculate_summed_mass_spectrum(self.hdf5_sciex)
		self.assertEqual(len(summed_spectrum_full['mz']), 18805)
		self.assertEqual(len(summed_spectrum_full['intens']), 18805)

		npt.assert_array_almost_equal(summed_spectrum_full['mz'], summed_spectrum_native['mz'])
		npt.assert_array_almost_equal(summed_spectrum_full['intens'], summed_spectrum_native['intens'])
