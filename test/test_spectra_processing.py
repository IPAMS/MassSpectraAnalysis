import unittest
import os
import numpy as np
import MassSpectraAnalysis.mass_spectra_low_level_processing as ms_processing


class TestBasicMSProcessing(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		mzml_base_path = os.path.join('test', 'mzml_testfiles')

		cls.mzml_droplet_uncompressed = os.path.join(mzml_base_path,
		                                             '11092022_ACNH2O_5050_PI10001.mzML')
		cls.mzml_droplet_compressed = os.path.join(mzml_base_path,
		                                             '11092022_ACNH2O_5050_PI10001.mzML.gz')

	def test_total_sum_calculation(self):

		sums_uncompressed = ms_processing.process_mzml(self.mzml_droplet_uncompressed, analysis_fct=ms_processing.spectrum_total_sum)
		sums_compressed = ms_processing.process_mzml(self.mzml_droplet_compressed, analysis_fct=ms_processing.spectrum_total_sum)

		self.assertAlmostEqual(sums_uncompressed[16], 563037.0)
		self.assertAlmostEqual(sums_compressed[16], 563037.0)
