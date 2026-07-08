import unittest
import os
import numpy as np
import numpy.testing as np_test
import matplotlib.pyplot as plt
import MassSpectraAnalysis.ms_analysis as ms_analysis
import MassSpectraAnalysis as ms
from .utils import save_synthetic_hdf5


class TestMSAnalysis(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		mzml_base_path = os.path.join('test', 'test_data_files')
		cls.mzml_droplet_bruker = os.path.join(mzml_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.mzML')
		cls.hdf5_droplet_bruker = os.path.join(mzml_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.h5')
		cls.mzml_droplet_bruker_gz = os.path.join(mzml_base_path, 'Bruker_uniform_MSn_11092022_ACNH2O_5050_PI10001.mzML.gz')
		cls.mzml_droplet_bruker_uniform = os.path.join(mzml_base_path, 'Bruker_MS1_220719001.mzML')
		cls.mzml_droplet_sciex = os.path.join(mzml_base_path, 'sciex', "03-001.mzML")
		cls.mzml_droplet_sciex_gz = os.path.join(mzml_base_path, 'sciex', "03-001.mzML.gz")
		cls.test_result_path = os.path.join('test', 'test_results')

	def test_summed_mass_spectrum_exceptions(self):
		pass
		#with self.assertRaises(ValueError):
		#	summed_spectrum = ms_analysis.calculate_summed_mass_spectrum(self.mzml_droplet_bruker)


	def test_summed_mass_spectrum_with_synthetic_data(self):

		hdf5_result_path = os.path.join(self.test_result_path, 'synthetic_hdf5_for_summation.h5')

		mz_0 = [10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0]
		mz_1 = [10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0      ]
		mz_2 = [      11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0]
		mz_3 = [10.0,             13.0, 14.0, 15.0, 16.0, 17.0]
		mz_4 = [                  13.0, 14.0, 15.0            ]
		mz_5 = [10.0, 11.00001, 12.0, 13.0, 14.99999, 17.0]

		in_0 = [1.0, 2.0, 1.0, 0.0, 0.0, 10.0, 20.0, 30.0]
		in_1 = [1.0, 2.0, 1.0, 0.0, 0.0, 10.0, 20.0      ]
		in_2 = [     2.0, 1.0, 2.5, 0.0, 10.0, 20.0, 30.0]
		in_3 = [1.0,           2.5, 0.0, 10.0, 20.0, 30.0]
		in_4 = [               2.5, 1.5, 10.0            ]
		in_5 = [1.0, 2.0, 1.0, 1.0,      10.0,       30.0]

		spectra = [
			{'id': 0, 'mz': mz_0, 'intens': in_0, 'scan_time': 0.1},
			{'id': 1, 'mz': mz_1, 'intens': in_1, 'scan_time': 0.2},
			{'id': 2, 'mz': mz_2, 'intens': in_2, 'scan_time': 0.3},
			{'id': 3, 'mz': mz_3, 'intens': in_3, 'scan_time': 0.4},
			{'id': 4, 'mz': mz_4, 'intens': in_4, 'scan_time': 0.5},
			{'id': 5, 'mz': mz_5, 'intens': in_5, 'scan_time': 0.6},
		]
		save_synthetic_hdf5(hdf5_result_path, spectra)


		summed_spectrum_1 = ms_analysis.calculate_summed_mass_spectrum(hdf5_result_path, summation_method='native')

		expected_mz_1 = np.array([10.0, 11.0, 11.00001, 12.0, 13.0, 14.0, 14.99999, 15.0, 16.0, 17.0])
		expected_intens_1 = np.array([4.0, 6.0, 2.0, 4.0, 8.5, 1.5, 10.0, 50.0, 80.0, 120.0])

		np_test.assert_array_almost_equal(expected_mz_1, summed_spectrum_1['mz'])
		np_test.assert_array_almost_equal(expected_intens_1, summed_spectrum_1['intens'])

		summed_spectrum_2 = ms_analysis.calculate_summed_mass_spectrum(hdf5_result_path, selected_spectra_ids=[3, 4, 5], summation_method='native')

		expected_mz_2 = np.array([10.0, 11.0, 11.00001, 12.0, 13.0, 14.0, 14.99999, 15.0, 16.0, 17.0])
		expected_intens_2 = np.array([2.0, 0.0, 2.0, 1.0, 6.0, 1.5, 10.0, 20.0, 20.0, 60.0])

		np_test.assert_array_almost_equal(expected_mz_2, summed_spectrum_2['mz'])
		np_test.assert_array_almost_equal(expected_intens_2, summed_spectrum_2['intens'])

		summed_spectrum_3 = ms_analysis.calculate_summed_mass_spectrum(hdf5_result_path, selected_spectra_ids=[3, 4], summation_method='native')

		expected_mz_3 = np.array([10.0, 13.0, 14.0, 15.0, 16.0, 17.0])
		expected_intens_3 = np.array([1.0, 5.0, 1.5, 20.0, 20.0, 30.0])

		np_test.assert_array_almost_equal(expected_mz_3, summed_spectrum_3['mz'])
		np_test.assert_array_almost_equal(expected_intens_3, summed_spectrum_3['intens'])

		summed_spectrum_4 = ms_analysis.calculate_summed_mass_spectrum(hdf5_result_path, selected_spectra_ids=[1, 2, 3], summation_method='native')

		expected_mz_4 = np.array([10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0])
		expected_intens_4 = np.array([2.0, 4.0, 2.0, 5.0, 0.0, 30.0, 60.0, 60.0])

		np_test.assert_array_almost_equal(expected_mz_4, summed_spectrum_4['mz'])
		np_test.assert_array_almost_equal(expected_intens_4, summed_spectrum_4['intens'])

	def test_summed_mass_spectrum_calculation_bruker(self):

		hdf5_path = os.path.join(self.test_result_path, 'Bruker_MSn_11092022_ACNH2O_5050_PI10001.h5')
		ms.save_spectra_hdf5(self.mzml_droplet_bruker, hdf5_path)

		summed_spectrum = ms_analysis.calculate_summed_mass_spectrum(hdf5_path, [10, 11, 12, 20, 30], summation_method='full')
		np_test.assert_array_equal(summed_spectrum['mz'].shape, [14001])
		self.assertAlmostEqual(summed_spectrum['mz'][0], 200)
		self.assertAlmostEqual(summed_spectrum['mz'][-1], 3000)

		np_test.assert_array_equal(summed_spectrum['intens'].shape, [14001])
		self.assertAlmostEqual(summed_spectrum['intens'][10850], 46.0)
		self.assertAlmostEqual(summed_spectrum['intens'][10855], 142)

		full_summed_spectrum = ms_analysis.calculate_summed_mass_spectrum(hdf5_path)

		self.assertEqual(full_summed_spectrum['mz'].shape[0], 14001)

	def test_summed_mass_spectrum_calculation_sciex(self):

		hdf5_path = os.path.join(self.test_result_path, 'sciex_03_001.h5')
		ms.save_spectra_hdf5(self.mzml_droplet_sciex_gz, hdf5_path)

		ms_analysis.sum_mass_spectrum(hdf5_path, selected_spectra_ids=[2])
		plt.savefig('test/test_results/summed_mass_spec_sciex_gz_mzml_indices.pdf')

		plotly_fig, ms_data = ms_analysis.sum_mass_spectrum(hdf5_path, time_range=(0.5, 0.8), plot_backend='plotly')
		plotly_fig.show()

	def test_summed_mass_spectrum_plotting_with_index_selection(self):

		ms_analysis.sum_mass_spectrum(self.hdf5_droplet_bruker, [10, 11, 12, 20, 30])
		plt.savefig('test/test_results/summed_mass_spec_bruker_individual_ids.pdf')

		ms_analysis.sum_mass_spectrum(self.hdf5_droplet_bruker, selected_spectra_ids=range(100, 120))
		plt.savefig('test/test_results/summed_mass_spec_bruker_range_ids.pdf')

		ms_analysis.sum_mass_spectrum(self.hdf5_droplet_bruker, range(100, 120), normalized=True)
		plt.savefig('test/test_results/summed_mass_spec_bruker_range_ids_normalized.pdf')
	#
	def test_summed_mass_spectrum_plotting_with_time_segment_selection(self):
		ms_analysis.sum_mass_spectrum(self.hdf5_droplet_bruker, time_range=(0, 100))
		plt.savefig('test/test_results/summed_mass_spec_bruker_time_segment_1.pdf')

		ms_analysis.sum_mass_spectrum(self.hdf5_droplet_bruker, time_range=(600, 700))
		plt.savefig('test/test_results/summed_mass_spec_bruker_time_segment_2.pdf')

		# Exception if selection is empty
		#with self.assertRaises(ValueError) as excep:
		#	ms_analysis.sum_mass_spectrum(self.hdf5_droplet_bruker, time_range=(0, 10))

		#expected_msg = 'Summed mass spectrum is empty'
		#self.assertEqual(str(excep.exception), expected_msg)

		# exception if ids and time range is done simultaneously
		with self.assertRaises(ValueError):
			ms_analysis.sum_mass_spectrum(self.hdf5_droplet_bruker,
			                              selected_spectra_ids=range(100, 120),
			                              time_range=(600, 700))


	def test_mass_spectra_animation_frame_export(self):
		frame_result_path = os.path.join(self.test_result_path,'test_animation_frames', 'frame_rendering_result')
		ms_analysis.render_single_mass_spectrum_frames(self.hdf5_droplet_bruker, frame_result_path,
		                                               selected_spectra_ids=(10, 20))