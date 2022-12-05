import unittest
import os
import numpy.testing as np_test
import matplotlib.pyplot as plt
import MassSpectraAnalysis.ms_analysis as ms_analysis
import MassSpectraAnalysis.ms_low_level_processing as ms_processing


class TestMSAnalysis(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		mzml_base_path = os.path.join('test', 'mzml_testfiles')
		cls.mzml_droplet = os.path.join(mzml_base_path, '11092022_ACNH2O_5050_PI10001.mzML.gz')

		cls.test_result_path = os.path.join('test', 'test_results')

	def test_chromatogram_filtering(self):
		chromatogram = ms_analysis.chromatogram_tic(self.mzml_droplet)

		# id based filtering:
		indices = [1, 2, 3, 10, 11, 12, 100, 101, 102, 150, 151]
		index_filtered = ms_analysis.filter_chromatogram(chromatogram, indices=indices)
		np_test.assert_array_equal(index_filtered.shape, [11, 3])
		np_test.assert_array_equal(index_filtered[6], [442.24096, 694279.0, 101])

		# time based filtering:
		time_start = 100.0
		time_stop = 200.0
		time_filtered = ms_analysis.filter_chromatogram(chromatogram, time_range=(time_start, time_stop))
		np_test.assert_array_equal(time_filtered.shape, [27, 3])

		for sample in time_filtered[:, 0]:
			self.assertTrue(time_start <= sample <= time_stop)

		# id and time based filtering:
		index_and_time_filtered = ms_analysis.filter_chromatogram(chromatogram, indices=indices,
		                                                          time_range=(time_start, time_stop))
		np_test.assert_array_equal(index_and_time_filtered.shape, [3, 3])

		for sample in index_and_time_filtered[:, 0]:
			self.assertTrue(time_start <= sample <= time_stop)

		# function based filtering:

		def filter_function(chroma_slice) -> bool:
			if chroma_slice[0] > 630 and (7.8e5 <= chroma_slice[1] <= 8.2e5):
				return True
			else:
				return False

		function_filtered = ms_analysis.filter_chromatogram(chromatogram, filter_function=filter_function)
		np_test.assert_array_equal(function_filtered.shape, [11, 3])

		for sample in function_filtered[:, 0]:
			self.assertTrue(sample > 630)

		for sample in function_filtered[:, 1]:
			self.assertTrue(7.8e5 <= sample <= 8.2e5)

	def test_chromatogram_saving_and_reading(self):
		chromatogram = ms_analysis.chromatogram_tic(self.mzml_droplet)

		chromatogram_file_path = os.path.join(self.test_result_path, 'test_chromatogram')
		ms_analysis.save_chromatogram(chromatogram_file_path, chromatogram)
		read_chromatogram = ms_analysis.load_chromatogram(chromatogram_file_path)

		np_test.assert_array_equal(chromatogram, read_chromatogram)

	def test_simple_intensity_histogram_from_mzml(self):

		ms_analysis.histogram(self.mzml_droplet,
		                      title='Full Histogram from MZML')
		plt.show()

	def test_full_intensity_histogram_from_mzml(self):

		ms_analysis.histogram(self.mzml_droplet,
		                      show_chromatogram=True,
		                      title='Full Histogram from MZML with chromatography plot')
		plt.show()

	def test_time_filtered_intensity_histogram_from_mzml(self):

		ms_analysis.histogram(self.mzml_droplet, time_range=(100, 200),
		                      title='Time Range Filtered from MZML')
		plt.show()

	def test_simple_intensity_histogram_from_chromatogram(self):

		chromatogram = ms_processing.process_mzml(self.mzml_droplet,
		                                          analysis_fct=ms_processing.spectrum_intensity_chromatogram)
		ms_analysis.histogram(chromatogram,
		                      title='Full Histogram from Chromatogram')
		plt.show()

	def test_time_filtered_intensity_histogram_from_chromatogram(self):

		chromatogram = ms_processing.process_mzml(self.mzml_droplet,
		                                          analysis_fct=ms_processing.spectrum_intensity_chromatogram)
		ms_analysis.histogram(chromatogram, time_range=(100, 200),
		                      show_chromatogram=True,
		                      title='Time Filtered Histogram from Chromatogram')
		plt.show()

	def test_index_filtered_intensity_histogram_from_chromatogram(self):

		chromatogram = ms_processing.process_mzml(self.mzml_droplet,
		                                          analysis_fct=ms_processing.spectrum_intensity_chromatogram)
		ms_analysis.histogram(chromatogram, indices=(10, 20, 30, 40),
		                      show_chromatogram=True,
		                      title='Index Filtered Histogram from Chromatogram')
		plt.show()

	def test_summed_mass_spectrum_calculation(self):

		summed_spectrum = ms_analysis.calculate_summed_mass_spectrum(self.mzml_droplet, [10, 11, 12, 20, 30])
		np_test.assert_array_equal(summed_spectrum['mz'].shape, [14001])
		self.assertAlmostEqual(summed_spectrum['mz'][0], 200)
		self.assertAlmostEqual(summed_spectrum['mz'][-1], 3000)

		np_test.assert_array_equal(summed_spectrum['intens'].shape, [14001])
		self.assertAlmostEqual(summed_spectrum['intens'][10850], 29)
		self.assertAlmostEqual(summed_spectrum['intens'][10855], 153)

	def test_summed_mass_spectrum_plotting(self):

		ms_analysis.sum_mass_spectrum(self.mzml_droplet, [10, 11, 12, 20, 30])
		plt.show()

		ms_analysis.sum_mass_spectrum(self.mzml_droplet, range(100, 120))
		plt.show()

		ms_analysis.sum_mass_spectrum(self.mzml_droplet, range(100, 120), normalized=True)
		plt.show()
