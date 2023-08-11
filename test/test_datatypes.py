import unittest
import os
import numpy.testing as np_test
import matplotlib.pyplot as plt
import MassSpectraAnalysis.data_types as data_types


class TestMeasurementClass(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		data_file_base_path = os.path.join('test', 'test_data_files')
		cls.mzml_droplet = os.path.join(data_file_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.mzML.gz')
		cls.hdf5_file_path = os.path.join(data_file_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.h5')

		cls.test_result_path = os.path.join('test', 'test_results')

	def test_basic_generation_of_measurement_object(self):
		measurement = data_types.Measurement(self.hdf5_file_path)
		self.assertEqual(len(measurement), 177)

		self.assertEqual(measurement[0].identifier, 0)
		self.assertEqual(measurement[-1].identifier, 176)

	def test_measurement_object_slicing(self):
		measurement = data_types.Measurement(self.hdf5_file_path)
		time_range = measurement.time_range(10, 50)

		self.assertEqual(len(time_range), 4)

		for spectrum in time_range:
			#print(spectrum.scan_time)
			self.assertTrue( 10 < spectrum.scan_time < 50)

		selected_spectra = measurement[10, 20, 30]
		self.assertEqual(len(selected_spectra), 3)
		self.assertEqual(selected_spectra[0].identifier, 10)
		self.assertEqual(selected_spectra[1].identifier, 20)

		sliced_spectra = measurement[10:20]
		self.assertEqual(len(sliced_spectra), 10)
		self.assertEqual(selected_spectra[0].identifier, 10)
		self.assertEqual(selected_spectra[-1].identifier, 30)
