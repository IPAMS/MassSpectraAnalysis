import unittest
import os
import MassSpectraAnalysis.data_types as data_types
import MassSpectraAnalysis.analysis_experimental as analysis_experimental

class TestMeasurementAnalysis(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		data_file_base_path = os.path.join('test', 'test_data_files')
		cls.hdf5_measurement_1 = os.path.join(data_file_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.h5')
		cls.mzml_measurement_2 = os.path.join(data_file_base_path, 'Bruker_MS1_220719001.mzML')

		cls.test_result_path = os.path.join('test', 'test_results')

	def test_chromatogram_plotting(self):

		measurement = data_types.Measurement(self.hdf5_measurement_1)

		plot_path = os.path.join(self.test_result_path, 'measurement_chromatogram_1.pdf')
		analysis_experimental.plot_chromatogram(measurement, export_fn=plot_path)

		if 'use_plotly' in os.environ.keys():
			analysis_experimental.plot_chromatogram(measurement, plot_mode='plotly')

	def test_mass_spectrum_plotting(self):

		measurement_1 = data_types.Measurement(self.hdf5_measurement_1)
		measurement_2 = data_types.Measurement(self.mzml_measurement_2)
		measurement_2_segment = measurement_2.time_range(100, 150)

		data_to_plot = ((measurement_1,'measurement 1'),)
		analysis_experimental.plot_mass_spectrum( data_to_plot, mode='sum',
		                                          export_fn=os.path.join(self.test_result_path,
		                                                                 'measurement_mass_spectrum_1_1.pdf'))
#
		analysis_experimental.plot_mass_spectrum( data_to_plot, mode='average',
		                                          export_fn=os.path.join(self.test_result_path,
		                                                                 'measurement_mass_spectrum_1_2.pdf'))
#
		analysis_experimental.plot_mass_spectrum(data_to_plot, mode='average', normalized=True,
		                                         export_fn=os.path.join(self.test_result_path,
	                                                                    'measurement_mass_spectrum_1_3.pdf'))

		with self.assertRaises(ValueError):
			analysis_experimental.plot_mass_spectrum(((measurement_2,'measurement 2'),), mode='sum',
			                                         export_fn=os.path.join(self.test_result_path,
			                                                                'measurement_mass_spectrum_1_4.pdf'))

		with self.assertRaises(ValueError):
			analysis_experimental.plot_mass_spectrum(((measurement_2,'measurement 2'),), mode='matplotlib',
			                                         export_fn=os.path.join(self.test_result_path,
			                                                                'measurement_mass_spectrum_1_5.pdf'))


		data_to_plot_2 = (
			(measurement_1, 'measurement 1'),
			(measurement_2_segment, 'measurement 2'),
		)

		analysis_experimental.plot_mass_spectrum( data_to_plot_2, mode='sum',
		                                          export_fn=os.path.join(self.test_result_path,
		                                                                 'measurement_mass_spectrum_2_1.pdf'))

		analysis_experimental.plot_mass_spectrum( data_to_plot_2, mode='sum', normalized= True,
		                                          export_fn=os.path.join(self.test_result_path,
		                                                                 'measurement_mass_spectrum_2_2.pdf'))


		if 'use_plotly' in os.environ.keys():
			analysis_experimental.plot_mass_spectrum(data_to_plot_2, mode='sum', plot_mode='plotly', normalized=True)

