import unittest
import os

import pymzml.run

import MassSpectraAnalysis as ms
import MassSpectraAnalysis.ms_basic_processing as ms_processing
import MassSpectraAnalysis.ms_analysis as ms_analysis
import MassSpectraAnalysis.chromatogram_analysis as chroma_analysis
import MassSpectraAnalysis.hdf5 as ms_hdf5
import numpy as np
import matplotlib.pyplot as plt
import numpy.testing as np_test
import matplotlib.pyplot as plt


class TestHDF5MSFiles(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		test_input_base_path = os.path.join('test', 'test_data_files')
		cls.mzml_droplet = os.path.join(test_input_base_path, 'Bruker_MSn_11092022_ACNH2O_5050_PI10001.mzML.gz')
		cls.bruker_mzml = os.path.join(test_input_base_path, 'Bruker_Combined_11162022_ACNH2O_PI10006.mzML')

		cls.mzml_droplet_sciex = os.path.join(test_input_base_path, "Bruker_MSn_2020_05_26_Troepfchen-RF_only_1.mzML")
		cls.mzml_droplet_sciex_gz = os.path.join(test_input_base_path, "Bruker_MSn_2020_05_26_Troepfchen-RF_only_1.mzML.gz")


		cls.test_result_path = os.path.join('test', 'test_results')
		cls.generated_hdf5_gzip_file_path = os.path.join('test', 'test_results', 'droplet_ms_gzip.h5')
		cls.generated_hdf5_lzf_file_path = os.path.join('test', 'test_results', 'droplet_ms_lzf.h5')
		cls.hdf5_file_path = os.path.join(test_input_base_path, 'Bruker_MSn_11092022_ACNH2O_5050_PI10001.h5')

	# def test_hdf5_writing_from_proteowizard_mzml(self):
	# 	with pymzml.run.Reader(self.mzml_droplet) as mzml_data:
	# 		mzml_spectrum_count = mzml_data.get_spectrum_count()
	# 		mzml_test_spectrum = mzml_data[100]
	#
	# 	# test uncompressed hdf5:
	# 	hdf5_uncompressed_result_path = os.path.join(self.test_result_path, 'droplet_ms_uncompressed.h5')
	# 	ms_processing.save_spectra_hdf5(self.mzml_droplet, hdf5_uncompressed_result_path, compression=None)
	# 	with ms_hdf5.Reader(hdf5_uncompressed_result_path) as hdf5_data:
	# 		self.assertEqual(hdf5_data.get_spectrum_count(), mzml_spectrum_count)
	# 		self.assertEqual(hdf5_data.uniform_spectra_file, True)
	# 		np_test.assert_array_equal(hdf5_data[99].intensity, mzml_test_spectrum.i)
	#
	# 		union_mz = hdf5_data.union_mz()
	# 		union_mz_diff = np.diff(union_mz)
	#
	# 		plt.plot(union_mz_diff)
	# 		plt.xlabel('sample')
	# 		plt.ylabel('m/z diff.')
	# 		plt.savefig(os.path.join(self.test_result_path, 'union_mz_diff_proteo.png'), dpi=150)
	#
	#
	# 	hdf5_gzip_result_path = os.path.join(self.test_result_path, 'droplet_ms_gzip.h5')
	# 	ms_processing.save_spectra_hdf5(self.mzml_droplet, hdf5_gzip_result_path, compression='gzip')
	# 	with ms_hdf5.Reader(hdf5_gzip_result_path) as hdf5_data:
	# 		self.assertEqual(hdf5_data.get_spectrum_count(), mzml_spectrum_count)
	# 		np_test.assert_array_equal(hdf5_data[99].intensity, mzml_test_spectrum.i)
	#
	# 	hdf5_lzf_result_path = os.path.join(self.test_result_path, 'droplet_ms_lzf.h5')
	# 	ms_processing.save_spectra_hdf5(self.mzml_droplet, hdf5_lzf_result_path, compression='lzf')
	# 	with ms_hdf5.Reader(hdf5_lzf_result_path) as hdf5_data:
	# 		self.assertEqual(hdf5_data.get_spectrum_count(), mzml_spectrum_count)
	# 		np_test.assert_array_equal(hdf5_data[99].intensity, mzml_test_spectrum.i)
	#
	def test_hdf5_writing_from_bruker_mzml(self):
		with pymzml.run.Reader(self.bruker_mzml) as mzml_data:
			mzml_spectrum_count = mzml_data.get_spectrum_count()
			mzml_test_spectrum = mzml_data[20]

		hdf5_bruker_result_path = os.path.join(self.test_result_path, 'bruker_ms.h5')
		ms_processing.save_spectra_hdf5(self.bruker_mzml, hdf5_bruker_result_path, compression='gzip')

		with ms_hdf5.Reader(hdf5_bruker_result_path) as hdf5_data:
			self.assertEqual(hdf5_data.uniform_spectra_file, False)
			self.assertEqual(hdf5_data.get_spectrum_count(), mzml_spectrum_count)
			self.assertEqual(len(hdf5_data.union_mz()), 376918)
			union_mz = hdf5_data.union_mz()
			union_mz_diff = np.diff(union_mz)
			plt.figure(figsize=(12, 6))
			plt.plot(union_mz_diff)
			plt.xlabel('sample')
			plt.ylabel('m/z diff.')
			plt.savefig(os.path.join(self.test_result_path, 'bruker_union_mz_diff.png'), dpi=150)

			np_test.assert_array_equal(hdf5_data[19].intensity, mzml_test_spectrum.i)
			np_test.assert_array_equal(hdf5_data[19].mz, mzml_test_spectrum.mz)

		sum_spectrum = ms.calculate_summed_mass_spectrum(hdf5_bruker_result_path)
	#
	# def test_hdf5_writing_from_sciex_mzml(self):
	# 	with pymzml.run.Reader(self.mzml_droplet_sciex) as mzml_data:
	# 		mzml_spectrum_count = mzml_data.get_spectrum_count()
	# 		mzml_test_spectrum = mzml_data[str(10)]
	#
	# 	hdf5_sciex_result_path = os.path.join(self.test_result_path, 'sciex_ms.h5')
	# 	ms_processing.save_spectra_hdf5(self.mzml_droplet_sciex, hdf5_sciex_result_path, compression='gzip')
	#
	# 	hdf5_sciex_result_path_gz = os.path.join(self.test_result_path, 'bruker_ms_gz.h5')
	# 	ms_processing.save_spectra_hdf5(self.mzml_droplet_sciex_gz, hdf5_sciex_result_path_gz, compression='gzip')
	#
	# 	with ms_hdf5.Reader(hdf5_sciex_result_path) as hdf5_data:
	# 		self.assertEqual(hdf5_data.uniform_spectra_file, False)
	# 		self.assertEqual(hdf5_data.get_spectrum_count(), mzml_spectrum_count)
	# 		self.assertEqual(len(hdf5_data.union_mz()), 11847)
	# 		union_mz = hdf5_data.union_mz()
	# 		union_mz_diff = np.diff(union_mz)
	# 		plt.figure(figsize=(12, 6))
	# 		plt.plot(union_mz_diff)
	# 		plt.xlabel('sample')
	# 		plt.ylabel('m/z diff.')
	# 		plt.savefig(os.path.join(self.test_result_path, 'sciex_union_mz_diff.png'), dpi=150)
	#
	# 		np_test.assert_array_equal(hdf5_data[9].intensity, mzml_test_spectrum.i)
	# 		np_test.assert_array_equal(hdf5_data[9].mz, mzml_test_spectrum.mz)
	#
	# 	with ms_hdf5.Reader(hdf5_sciex_result_path_gz) as hdf5_data_gz:
	# 		self.assertEqual(hdf5_data_gz.uniform_spectra_file, False)
	# 		self.assertEqual(hdf5_data_gz.get_spectrum_count(), mzml_spectrum_count)
	# 		self.assertEqual(len(hdf5_data_gz.union_mz()), 11847)
	#
	# 		np_test.assert_array_equal(hdf5_data_gz[9].intensity, mzml_test_spectrum.i)
	# 		np_test.assert_array_equal(hdf5_data_gz[9].mz, mzml_test_spectrum.mz)
	#
	# 	#sum_spectrum = ms.calculate_summed_mass_spectrum(hdf5_sciex_result_path_gz)
	#
	# def test_hdf5_reader_edge_cases(self):
	# 	with ms_hdf5.Reader(self.generated_hdf5_gzip_file_path) as hdf5_data:
	# 		with self.assertRaises(ValueError):
	# 			data = hdf5_data[5000]
	#
	# 		with self.assertRaises(KeyError):
	# 			data = hdf5_data[-1]
	#
	# def test_summed_mass_spectrum_calculation(self):
	# 	summed_spectrum = ms_analysis.calculate_summed_mass_spectrum(self.generated_hdf5_gzip_file_path, [10, 11, 12, 20, 30])
	# 	np_test.assert_array_equal(summed_spectrum['mz'].shape, [14001])
	# 	self.assertAlmostEqual(summed_spectrum['mz'][0], 200)
	# 	self.assertAlmostEqual(summed_spectrum['mz'][-1], 3000)
	#
	# 	np_test.assert_array_equal(summed_spectrum['intens'].shape, [14001])
	# 	self.assertAlmostEqual(summed_spectrum['intens'][10850], 29)
	# 	self.assertAlmostEqual(summed_spectrum['intens'][10855], 153)
	#
	# def test_summed_mass_spectrum_plotting(self):
	# 	ms_analysis.sum_mass_spectrum(self.generated_hdf5_gzip_file_path, [10, 11, 12, 20, 30])
	# 	plt.savefig('test/test_results/summed_mass_spec_individual_ids_hdf5.pdf')
	#
	# 	ms_analysis.sum_mass_spectrum(self.generated_hdf5_gzip_file_path, range(100, 120))
	# 	plt.savefig('test/test_results/summed_mass_spec_range_ids_hdf5.pdf')
	#
	# 	ms_analysis.sum_mass_spectrum(self.generated_hdf5_gzip_file_path, range(100, 120), normalized=True)
	# 	plt.savefig('test/test_results/summed_mass_spec_range_ids_normalized_hdf5.pdf')
	#
	# def test_basic_chromatogram(self):
	# 	chromatogram = chroma_analysis.chromatogram_tic(self.generated_hdf5_lzf_file_path)
	# 	np_test.assert_array_equal(chromatogram.shape, [177, 3])
	#
	# 	chromatogram_file_path = os.path.join(self.test_result_path, 'test_chromatogram_hdf5')
	# 	chroma_analysis.save_chromatogram(chromatogram_file_path, chromatogram)
	#
	# def test_complex_chromatogram_filtering(self):
	# 	chromatogram = chroma_analysis.chromatogram_tic(self.generated_hdf5_lzf_file_path)
	#
	# 	def intens_range_function(min_intens, max_intens):
	# 		return lambda chroma_slice: min_intens <= chroma_slice[1] <= max_intens
	#
	# 	def get_index(chromatogram):
	# 		return [int(index) for index in chromatogram[:, 2]]
	#
	# 	high_intens = chroma_analysis.filter_chromatogram(chromatogram, filter_function=intens_range_function(6e5, 8e5))
	# 	chroma_analysis.plot_histogram(high_intens, show_chromatogram=True)
	# 	plt.savefig(os.path.join(self.test_result_path, 'intensity_filtered_chromatogram_hdf5.pdf'))
	#
	# 	high_intens_indices = get_index(high_intens)
	# 	ms_analysis.sum_mass_spectrum(self.generated_hdf5_gzip_file_path, high_intens_indices)
	# 	plt.savefig(os.path.join(self.test_result_path, 'intensity_filtered_spectrum_hdf5.pdf'))
	#
	# 	# check if summed intensity is in accordance with chromatogram
	# 	spectrum = ms_analysis.calculate_summed_mass_spectrum(self.generated_hdf5_gzip_file_path, [high_intens_indices[5]])
	# 	self.assertAlmostEqual(high_intens[5, 1], np.sum(spectrum['intens']))
	#
	# def test_chromatogram_histogram(self):
	# 	chroma_analysis.plot_histogram(self.hdf5_file_path, bins=100, show_chromatogram=True, time_range=(100, 300))
	# 	plt.savefig(os.path.join(self.test_result_path, 'chromatogram_histogram_hdf5.pdf'))
