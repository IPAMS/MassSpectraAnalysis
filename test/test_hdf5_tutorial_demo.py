import unittest
import os

import pymzml.run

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
		cls.bruker_mzml = os.path.join(test_input_base_path, 'Bruker_MSn_11162022_ACNH2O_PI10006.mzML')
		cls.test_result_path = os.path.join('test', 'test_results')
		cls.generated_hdf5_gzip_file_path = os.path.join('test', 'test_results', 'droplet_ms_gzip.h5')
		cls.generated_hdf5_lzf_file_path = os.path.join('test', 'test_results', 'droplet_ms_lzf.h5')
		cls.hdf5_file_path = os.path.join(test_input_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.h5')

	def test_chromatogram_histogram(self):
		chroma_analysis.plot_histogram(self.hdf5_file_path, bins=100, show_chromatogram=True, time_range=(100, 300))
		plt.savefig(os.path.join(self.test_result_path, 'chromatogram_histogram_hdf5.pdf'))