import unittest
import os
import numpy.testing as np_test
import matplotlib.pyplot as plt
import MassSpectraAnalysis.ms_analysis as ms_analysis


class TestHDF5MSFiles(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		mzml_base_path = os.path.join('test', 'mzml_testfiles')
		cls.mzml_droplet = os.path.join(mzml_base_path, '11092022_ACNH2O_5050_PI10001.mzML.gz')

		cls.test_result_path = os.path.join('test', 'test_results')

	def test_hdf5_writing_from_mzml(self):
		pass