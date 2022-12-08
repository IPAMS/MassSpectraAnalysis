import unittest
import os
import MassSpectraAnalysis.hdf5 as ms_hdf5


class TestHDF5MSFiles(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		mzml_base_path = os.path.join('test', 'mzml_testfiles')
		cls.mzml_droplet = os.path.join(mzml_base_path, '11092022_ACNH2O_5050_PI10001.mzML.gz')

		cls.test_result_path = os.path.join('test', 'test_results')

	def test_hdf5_writing_from_mzml(self):
		hdf5_result_path = os.path.join(self.test_result_path, 'droplet_ms.hdf5')
		ms_hdf5.save_spectra_hdf5(self.mzml_droplet, hdf5_result_path)

