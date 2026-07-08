import unittest
import os
import re

import pymzml.run

import MassSpectraAnalysis.ms_basic_processing as ms_processing
import MassSpectraAnalysis.hdf5 as ms_hdf5
from .utils import save_synthetic_hdf5
import numpy as np
import numpy.testing as np_test


class TestHDF5MSFiles(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		test_input_base_path = os.path.join('test', 'test_data_files')
		cls.bruker_mzml_MSn = os.path.join(test_input_base_path, 'Bruker_MSn_11092022_ACNH2O_5050_PI10001.mzML.gz')
		cls.bruker_mzml_MS1 = os.path.join(test_input_base_path, 'Bruker_MS1_220719001.mzML')
		cls.bruker_mzml_combined = os.path.join(test_input_base_path, 'Bruker_Combined_11162022_ACNH2O_PI10006.mzML')
		# TODO: test uniform writing

		cls.sciex_mzml_histidin_MS = os.path.join(test_input_base_path, 'sciex', '20240507-Histidin001.mzML')
		cls.sciex_mzml_03_001_MS = os.path.join(test_input_base_path, 'sciex', '03-001.mzML')
		cls.sciex_mzml_droplets_1 = os.path.join(test_input_base_path, 'sciex', '2020_05_26_Troepfchen-RF_only_1.mzML')
		cls.sciex_mzml_ce_scan = os.path.join(test_input_base_path, 'sciex', 'ACN90_DMS_CE_PI-DS_DMS_CE_PI_ACN90_11.mzML')
		#cls.mzml_droplet_sciex = os.path.join(test_input_base_path, "Bruker_MSn_2020_05_26_Troepfchen-RF_only_1.mzML")
		#cls.mzml_droplet_sciex_gz = os.path.join(test_input_base_path, "Bruker_MSn_2020_05_26_Troepfchen-RF_only_1.mzML.gz")

		cls.test_result_path = os.path.join('test', 'test_results')
		cls.generated_hdf5_gzip_file_path = os.path.join('test', 'test_results', 'droplet_ms_gzip.h5')
		cls.generated_hdf5_lzf_file_path = os.path.join('test', 'test_results', 'droplet_ms_lzf.h5')
		cls.hdf5_file_path = os.path.join(test_input_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.h5')

	def test_hdf5_file_structure_reading(self):
		file_structure = ms_hdf5.hdf5_file_structure(self.hdf5_file_path)

		self.assertEqual(file_structure['uniform_file'], True)

	def test_synthetic_hdf5_writing(self):
		hdf5_result_path = os.path.join(self.test_result_path, 'synthetic_hdf5.h5')

		mz = np.linspace(10, 20, 10)

		intens_0 = np.zeros(10)
		intens_0[:2] = 10

		intens_1 = np.zeros(10)
		intens_1[4:8] = 20

		intens_2 = np.zeros(10)
		intens_2[7:] = 30

		spectra = [
			{'id': 'synth_spectrum_0', 'mz': mz, 'intens': intens_0, 'scan_time': 0.1},
			{'id': 'synth_spectrum_1', 'mz': mz, 'intens': intens_1, 'scan_time': 0.2},
			{'id': 'synth_spectrum_2', 'mz': mz, 'intens': intens_2, 'scan_time': 0.3},
		]
		save_synthetic_hdf5(hdf5_result_path, spectra)

		with ms_hdf5.Reader(hdf5_result_path) as hdf5_data:
			self.assertEqual(False, hdf5_data.uniform_spectra_file)
			self.assertEqual(3, hdf5_data.get_spectrum_count())
			self.assertEqual(10, len(hdf5_data.union_mz()))

			np_test.assert_array_equal(hdf5_data[0].mz, mz)
			np_test.assert_array_equal(hdf5_data[0].intensity, intens_0)
			np_test.assert_array_equal(hdf5_data[1].intensity, intens_1)
			np_test.assert_array_equal(hdf5_data[2].intensity, intens_2)

			np_test.assert_array_equal(hdf5_data[0].scan_time, 0.1)
			np_test.assert_array_equal(hdf5_data[1].scan_time, 0.2)
			np_test.assert_array_equal(hdf5_data[2].scan_time, 0.3)

	def test_hdf5_writing_from_bruker_mzml_MS1(self):
		with pymzml.run.Reader(self.bruker_mzml_MS1) as mzml_data:
			mzml_spectrum_count = mzml_data.get_spectrum_count()
			mzml_test_spectrum_1 = mzml_data[10]
			mzml_test_spectrum_2 = mzml_data[90]

		hdf5_result_path = os.path.join(self.test_result_path, 'bruker_from_mzml_MS1.h5')
		ms_processing.save_spectra_hdf5(self.bruker_mzml_MS1, hdf5_result_path, compression='gzip')

		with ms_hdf5.Reader(hdf5_result_path) as hdf5_data:
			self.assertEqual(False, hdf5_data.uniform_spectra_file)
			self.assertEqual(mzml_spectrum_count, hdf5_data.get_spectrum_count())
			self.assertEqual(17461, len(hdf5_data.union_mz()))

			np_test.assert_array_equal(hdf5_data[9].intensity, mzml_test_spectrum_1.i)
			np_test.assert_array_equal(hdf5_data[9].mz, mzml_test_spectrum_1.mz)
			self.assertEqual(2426, len(hdf5_data[9].mz))

			np_test.assert_array_equal(hdf5_data[89].intensity, mzml_test_spectrum_2.i)
			np_test.assert_array_equal(hdf5_data[89].mz, mzml_test_spectrum_2.mz)
			self.assertEqual(15521, len(hdf5_data[89].mz))

	def test_hdf5_writing_from_bruker_mzml_combined(self):

		with pymzml.run.Reader(self.bruker_mzml_combined) as mzml_data:
			mzml_spectrum_count = mzml_data.get_spectrum_count()
			mzml_test_spectrum = mzml_data[20]

		hdf5_result_path = os.path.join(self.test_result_path, 'bruker_from_mzml_combined.h5')
		ms_processing.save_spectra_hdf5(self.bruker_mzml_combined, hdf5_result_path, compression='gzip')

		with ms_hdf5.Reader(hdf5_result_path) as hdf5_data:
			self.assertEqual(False, hdf5_data.uniform_spectra_file)
			self.assertEqual(hdf5_data.get_spectrum_count(), mzml_spectrum_count)
			self.assertEqual(376918, len(hdf5_data.union_mz()))

			np_test.assert_array_equal(hdf5_data[19].intensity, mzml_test_spectrum.i)
			np_test.assert_array_equal(hdf5_data[19].mz, mzml_test_spectrum.mz)

	def test_hdf5_writing_from_sciex_mzml_combined(self):
		with pymzml.run.Reader(self.bruker_mzml_combined, build_index_from_scratch=True) as mzml_data:
			mzml_test_spectrum = mzml_data[20]
			self.assertEqual(mzml_data.get_spectrum_count(), 1155)
			self.assertEqual(len(mzml_test_spectrum.i), 502)

	def test_hdf5_writing_from_sciex_mzml_droplets(self):
		index_re_sciex = re.compile(
			b'<offset idRef=\"sample=(?P<sample>[0-9]*) period=(?P<period>[0-9]*) cycle=(?P<ID>[0-9]*) experiment=(?P<experiment>[0-9]*)\">(?P<offset>[0-9]*)</offset>'
		)
		with pymzml.run.Reader(self.sciex_mzml_droplets_1, index_regex=index_re_sciex, build_index_from_scratch=True) as mzml_data:
			mzml_test_spectrum = mzml_data[10]
			self.assertEqual(mzml_data.get_spectrum_count(), 61)
			self.assertEqual(len(mzml_test_spectrum.i), 3023)


		hdf5_result_path = os.path.join(self.test_result_path, 'sciex_from_mzml_droplets_1.h5')
		ms_processing.save_spectra_hdf5(self.sciex_mzml_droplets_1, hdf5_result_path, compression='gzip')

		with ms_hdf5.Reader(hdf5_result_path) as hdf5_data:
			self.assertEqual(hdf5_data.uniform_spectra_file, False)
			self.assertEqual(hdf5_data.get_spectrum_count(), 61)
			self.assertEqual(len(hdf5_data.union_mz()), 11847)
			self.assertAlmostEqual(hdf5_data[0].scan_time, 0.0)
			self.assertAlmostEqual(hdf5_data[1].scan_time, 0.176466666667)

	def test_hdf5_writing_from_sciex_mzml_ce_scan(self):
		index_re_sciex = re.compile(
			b'<offset idRef=\"sample=(?P<sample>[0-9]*) period=(?P<period>[0-9]*) cycle=(?P<ID>[0-9]*) experiment=(?P<experiment>[0-9]*)\">(?P<offset>[0-9]*)</offset>'
		)
		with pymzml.run.Reader(self.sciex_mzml_ce_scan, index_regex=index_re_sciex, build_index_from_scratch=True) as mzml_data:
			mzml_test_spectrum = mzml_data[10]
			self.assertEqual(mzml_data.get_spectrum_count(), 178)
			self.assertEqual(len(mzml_test_spectrum.i), 212)


		hdf5_result_path = os.path.join(self.test_result_path, 'sciex_from_mzml_ce_scan.h5')
		ms_processing.save_spectra_hdf5(self.sciex_mzml_ce_scan, hdf5_result_path, compression='gzip')

		with ms_hdf5.Reader(hdf5_result_path) as hdf5_data:
			self.assertEqual(hdf5_data.uniform_spectra_file, False)
			self.assertEqual(hdf5_data.get_spectrum_count(), 178)
			self.assertEqual(len(hdf5_data.union_mz()), 4866)
			self.assertAlmostEqual(hdf5_data[0].scan_time, 0.0)
			self.assertAlmostEqual(hdf5_data[1].scan_time, 0.1666)
