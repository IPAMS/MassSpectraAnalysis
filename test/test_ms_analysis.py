import unittest
import os
import numpy.testing as np_test
import matplotlib.pyplot as plt
import MassSpectraAnalysis.ms_analysis as ms_analysis


class TestMSAnalysis(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		mzml_base_path = os.path.join('test', 'test_data_files')
		cls.mzml_droplet = os.path.join(mzml_base_path, '11092022_ACNH2O_5050_PI10001.mzML.gz')
		cls.h5_droplet = os.path.join(mzml_base_path, '11092022_ACNH2O_5050_PI10001.h5')

		cls.test_result_path = os.path.join('test', 'test_results')

	def test_summed_mass_spectrum_calculation(self):

		summed_spectrum = ms_analysis.calculate_summed_mass_spectrum(self.mzml_droplet, [10, 11, 12, 20, 30])
		np_test.assert_array_equal(summed_spectrum['mz'].shape, [14001])
		self.assertAlmostEqual(summed_spectrum['mz'][0], 200)
		self.assertAlmostEqual(summed_spectrum['mz'][-1], 3000)

		np_test.assert_array_equal(summed_spectrum['intens'].shape, [14001])
		self.assertAlmostEqual(summed_spectrum['intens'][10850], 29)
		self.assertAlmostEqual(summed_spectrum['intens'][10855], 153)

	def test_summed_mass_spectrum_plotting_with_index_selection(self):

		ms_analysis.sum_mass_spectrum(self.mzml_droplet, [10, 11, 12, 20, 30])
		plt.savefig('test/test_results/summed_mass_spec_individual_ids.pdf')

		ms_analysis.sum_mass_spectrum(self.h5_droplet, [10, 11, 12, 20, 30])
		plt.savefig('test/test_results/summed_mass_spec_individual_ids_h5.pdf')

		ms_analysis.sum_mass_spectrum(self.mzml_droplet, selected_spectra_ids=range(100, 120))
		plt.savefig('test/test_results/summed_mass_spec_range_ids.pdf')

		ms_analysis.sum_mass_spectrum(self.mzml_droplet, range(100, 120), normalized=True)
		plt.savefig('test/test_results/summed_mass_spec_range_ids_normalized.pdf')

	def test_summed_mass_spectrum_plotting_with_time_segment_selection(self):

		ms_analysis.sum_mass_spectrum(self.mzml_droplet, time_range=(0, 100))
		plt.savefig('test/test_results/summed_mass_spec_time_segment_1.pdf')

		ms_analysis.sum_mass_spectrum(self.h5_droplet, time_range=(0, 100))
		plt.savefig('test/test_results/summed_mass_spec_time_segment_1_h5.pdf')

		ms_analysis.sum_mass_spectrum(self.mzml_droplet, time_range=(600, 700))
		plt.savefig('test/test_results/summed_mass_spec_time_segment_2.pdf')

		# Exception if selection is empty
		with self.assertRaises(ValueError) as excep:
			ms_analysis.sum_mass_spectrum(self.mzml_droplet, time_range=(0, 10))

		expected_msg = 'Summed mass spectrum is empty'
		self.assertEquals(str(excep.exception), expected_msg)

		# exception if ids and time range is done simultaneously
		with self.assertRaises(ValueError):
			ms_analysis.sum_mass_spectrum(self.mzml_droplet,
			                              selected_spectra_ids=range(100, 120),
			                              time_range=(600, 700))

