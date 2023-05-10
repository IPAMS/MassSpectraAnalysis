import unittest
import os

import pymzml.run

import MassSpectraAnalysis as ms


class TestHDF5MSFiles(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		test_input_base_path = os.path.join('test', 'test_data_files')
		cls.mzml_droplet = os.path.join(test_input_base_path, '11092022_ACNH2O_5050_PI10001.mzML.gz')
		cls.bruker_mzml = os.path.join(test_input_base_path, 'bruker_test_file_11162022_ACNH2O_PI10006.mzML')
		cls.test_result_path = os.path.join('test', 'test_results')
		cls.generated_hdf5_gzip_file_path = os.path.join('test', 'test_results', 'droplet_ms_gzip.h5')
		cls.generated_hdf5_lzf_file_path = os.path.join('test', 'test_results', 'droplet_ms_lzf.h5')
		cls.hdf5_file_path = os.path.join(test_input_base_path, '11092022_ACNH2O_5050_PI10001.h5')

	def test_hdf5_poster(self):
		chroma_Tic0 = ms.chromatogram_tic('/Users/dystopic/BTBox/Science/publish/DGMS/2023/Poster_Laura/Laura/Reserpin_EtOHH2O_Gas_Temp0__01_37.h5')