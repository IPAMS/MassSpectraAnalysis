import unittest
import os
import numpy as np
import numpy.testing as np_test
import MassSpectraAnalysis.ms_basic_processing as ms_processing
import MassSpectraAnalysis.spectrum_tools as spec_tools
import pymzml
import matplotlib.pyplot as plt


def plot_diff_mz(mzml_file):
	with pymzml.run.Reader(mzml_file, index_regex=None) as mzml_data:
		mz = []
		for spectrum_mzml in mzml_data:
			mz.append(spectrum_mzml.mz)


		lengths = [len(m) for m in mz]

		print(lengths)
		union_mz = spec_tools.union_mz(mz)
		diff_mz = np.diff(union_mz)

		#print(union_mz)
		print(diff_mz)


		plt.subplot(2,1,1)
		plt.plot(diff_mz)
		plt.subplot(2, 1, 2)
		plt.hist(diff_mz, bins=500, log=True)
		plt.xlim(0,1)
		plt.show()

		print(f'max: {np.max(diff_mz)}, min: {np.min(diff_mz)}')

class TestMZML(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		mzml_base_path = os.path.join('test', 'test_data_files')

		cls.mzml_uniform = os.path.join(mzml_base_path,'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.mzML')
		cls.mzml_uniform_2 = os.path.join(mzml_base_path, 'Bruker_MS1_220719001.mzML')
		cls.mzml_variable = os.path.join(mzml_base_path, 'Bruker_MSn_2020_05_26_Troepfchen-RF_only_1.mzML')
		cls.mzml_variable_2 = os.path.join(mzml_base_path, 'Bruker_MSn_2020_05_26_Troepfchen-RF_only_1.mzML')
		cls.sciex_1 = os.path.join(mzml_base_path, 'sciex', '03-001.mzML')


	def test_mzml_mz_vectors(self):

		#with pymzml.run.Reader(self.mzml_uniform, index_regex=None) as mzml_data:
		#	for spectrum_mzml in mzml_data:
		#		print(spectrum_mzml.mz)

		#plot_diff_mz(self.mzml_uniform)
		#plot_diff_mz(self.mzml_variable)
		plot_diff_mz(self.sciex_1)
		#plot_diff_mz(self.mzml_variable_2)