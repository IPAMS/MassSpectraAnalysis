import unittest
import os
import numpy.testing as np_test
import matplotlib.pyplot as plt
import MassSpectraAnalysis.ms_analysis as ms_analysis
import MassSpectraAnalysis as ms
import numpy as np
import matplotlib.pyplot as plt


class TestMSAnalysis(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		mzml_base_path = os.path.join('test', 'test_data_files')
		cls.mzml_droplet_bruker = os.path.join(mzml_base_path, 'Bruker_MSn_11092022_ACNH2O_5050_PI10001.mzML')
		cls.mzml_droplet_bruker_gz = os.path.join(mzml_base_path, 'Bruker_MSn_11092022_ACNH2O_5050_PI10001.mzML.gz')
		cls.mzml_droplet_bruker_uniform = os.path.join(mzml_base_path, 'Bruker_MS1_220719001.mzML')
		cls.mzml_droplet_sciex = os.path.join(mzml_base_path, "Bruker_MSn_2020_05_26_Troepfchen-RF_only_1.mzML")
		cls.mzml_droplet_sciex_gz = os.path.join(mzml_base_path, "Bruker_MSn_2020_05_26_Troepfchen-RF_only_1.mzML.gz")
		cls.test_result_path = os.path.join('test', 'test_results')

	def test_summed_mass_spectrum_calculation_bruker(self):

		summed_spectrum = ms_analysis.calculate_summed_mass_spectrum(self.mzml_droplet_bruker, [10, 11, 12, 20, 30])
		np_test.assert_array_equal(summed_spectrum['mz'].shape, [14001])
		self.assertAlmostEqual(summed_spectrum['mz'][0], 200)
		self.assertAlmostEqual(summed_spectrum['mz'][-1], 3000)

		np_test.assert_array_equal(summed_spectrum['intens'].shape, [14001])
		self.assertAlmostEqual(summed_spectrum['intens'][10850], 29)
		self.assertAlmostEqual(summed_spectrum['intens'][10855], 153)

		full_summed_spectrum = ms_analysis.calculate_summed_mass_spectrum(self.mzml_droplet_bruker)

		self.assertEqual(full_summed_spectrum['mz'].shape[0], 14001)

	def test_summed_mass_spectrum_calculation_sciex(self):

		#mz, intens = ms.calculate_summed_mass_spectrum(self.mzml_droplet_sciex, uniform_spectra=False)
		# ms_analysis.sum_mass_spectrum(self.mzml_droplet_sciex, vendor='Sciex')
		# plt.savefig('test/test_results/summed_mass_spec_sciex_mzml_full.pdf')
		#
		#ms_analysis.sum_mass_spectrum(self.mzml_droplet_sciex, selected_spectra_ids=[1, 2], vendor='Sciex')
		#plt.savefig('test/test_results/summed_mass_spec_sciex_mzml_indices.pdf')
		#
		# ms_analysis.sum_mass_spectrum(self.mzml_droplet_sciex, time_range=(0.5, 0.8), vendor='Sciex')
		# plt.savefig('test/test_results/summed_mass_spec_sciex_mzml_time.pdf')
		#
		#ms_analysis.sum_mass_spectrum(self.mzml_droplet_sciex_gz, vendor='Sciex')
		#plt.savefig('test/test_results/summed_mass_spec_sciex_gz_mzml_full.pdf')

		ms_analysis.sum_mass_spectrum(self.mzml_droplet_sciex_gz, selected_spectra_ids=[2], vendor='Sciex')
		plt.savefig('test/test_results/summed_mass_spec_sciex_gz_mzml_indices.pdf')

		#ms_analysis.sum_mass_spectrum(self.mzml_droplet_sciex_gz, time_range=(0.5, 0.8), vendor='Sciex')
		#plt.savefig('test/test_results/summed_mass_spec_sciex_gz_mzml_time.pdf')


	def test_summed_mass_spectrum_plotting_with_index_selection(self):

		ms_analysis.sum_mass_spectrum(self.mzml_droplet_bruker, [10, 11, 12, 20, 30])
		plt.savefig('test/test_results/summed_mass_spec_bruker_individual_ids.pdf')

		ms_analysis.sum_mass_spectrum(self.mzml_droplet_bruker, selected_spectra_ids=range(100, 120))
		plt.savefig('test/test_results/summed_mass_spec_bruker_range_ids.pdf')

		ms_analysis.sum_mass_spectrum(self.mzml_droplet_bruker, range(100, 120), normalized=True)
		plt.savefig('test/test_results/summed_mass_spec_bruker_range_ids_normalized.pdf')
	#
	def test_summed_mass_spectrum_plotting_with_time_segment_selection(self):
		ms_analysis.sum_mass_spectrum(self.mzml_droplet_bruker, time_range=(0, 100))
		plt.savefig('test/test_results/summed_mass_spec_bruker_time_segment_1.pdf')

		ms_analysis.sum_mass_spectrum(self.mzml_droplet_bruker, time_range=(600, 700))
		plt.savefig('test/test_results/summed_mass_spec_bruker_time_segment_2.pdf')

		# Exception if selection is empty
		with self.assertRaises(ValueError) as excep:
			ms_analysis.sum_mass_spectrum(self.mzml_droplet_bruker, time_range=(0, 10))

		expected_msg = 'Summed mass spectrum is empty'
		self.assertEqual(str(excep.exception), expected_msg)

		# exception if ids and time range is done simultaneously
		with self.assertRaises(ValueError):
			ms_analysis.sum_mass_spectrum(self.mzml_droplet_bruker,
			                              selected_spectra_ids=range(100, 120),
			                              time_range=(600, 700))
