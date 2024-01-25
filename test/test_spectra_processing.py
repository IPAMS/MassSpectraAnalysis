import unittest
import os
import numpy as np
import numpy.testing as np_test
import MassSpectraAnalysis.ms_basic_processing as ms_processing
import MassSpectraAnalysis.spectrum_tools as spec_tools


class TestBasicMSProcessing(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        test_data_base_path = os.path.join('test', 'test_data_files')

        cls.mzml_droplet_uncompressed = os.path.join(test_data_base_path,
                                                     'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.mzML')
        cls.mzml_droplet_compressed = os.path.join(test_data_base_path,
                                                   'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.mzML.gz')
        cls.hdf5_bruker_uniform = os.path.join(test_data_base_path,
                                                     'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.h5')

    def test_mz_filestructure_reading(self):

        file_structure_mzml = ms_processing.file_mz_structure(self.mzml_droplet_compressed)
        self.assertFalse(file_structure_mzml['uniform_file'])

    def test_total_sum_calculation(self):

        sums_uncompressed = ms_processing.process_file(self.mzml_droplet_uncompressed,
                                                       analysis_fct=spec_tools.spectrum_total_sum)
        sums_compressed = ms_processing.process_file(self.mzml_droplet_compressed,
                                                     analysis_fct=spec_tools.spectrum_total_sum)

        self.assertEqual(type(sums_uncompressed), np.ndarray)
        self.assertEqual(type(sums_compressed), np.ndarray)

        np_test.assert_array_equal(sums_uncompressed.shape, [177])
        np_test.assert_array_equal(sums_compressed.shape, [177])

        self.assertAlmostEqual(sums_uncompressed[16], 563037.0)
        self.assertAlmostEqual(sums_compressed[16], 563037.0)

    def test_basic_chromatogram_calculation(self):

        chromatogram = ms_processing.process_file(self.mzml_droplet_compressed,
                                                  analysis_fct=spec_tools.spectrum_intensity_chromatogram)

        self.assertEqual(type(chromatogram), np.ndarray)
        np_test.assert_array_equal(chromatogram.shape, [177, 3])

        np_test.assert_array_almost_equal(chromatogram[16, :], [133.425984, 563037.0, 16])
        np_test.assert_array_almost_equal(chromatogram[100, :], [442.24096, 694279.0, 100])

    def test_indexed_spectrum_processing(self):

        indices = [1, 10, 20, 101]  # mzml file is 1 based indexed
        result = ms_processing.process_file(self.mzml_droplet_compressed,
                                            identifiers=indices,
                                            analysis_fct=spec_tools.spectrum_intensity_chromatogram)

        self.assertEqual(type(result), np.ndarray)
        np_test.assert_array_equal(result.shape, [4, 3])
        np_test.assert_array_almost_equal(result[3, :], [442.24096, 694279.0, 100])

    def test_scan_time_range_spectrum_processing(self):

        time_start = 100.0
        time_stop = 200.0
        result = ms_processing.process_file(self.mzml_droplet_compressed,
                                            time_range=(time_start, time_stop),
                                            analysis_fct=spec_tools.spectrum_intensity_chromatogram)

        np_test.assert_array_equal(result.shape, [27, 3])

        self.assertAlmostEqual(result[0, 0], 105.00896)
        self.assertAlmostEqual(result[-1, 0], 198.76896)

        for sample in result[:, 0]:
            self.assertTrue(time_start <= sample <= time_stop)

    def test_scan_time_range_and_indexed_spectrum_processing(self):

        time_start = 100.0
        time_stop = 200.0

        indices = [1, 10, 20, 21, 22, 100, 101, 102]  # mzml file is 1 based indexed
        result = ms_processing.process_file(self.mzml_droplet_compressed,
                                            time_range=(time_start, time_stop),
                                            identifiers=indices,
                                            analysis_fct=spec_tools.spectrum_intensity_chromatogram)

        np_test.assert_array_equal(result.shape, [4, 3])

        for sample in result[:, 0]:
            self.assertTrue(time_start <= sample <= time_stop)

class TestSpectrumTools(unittest.TestCase):

    def test_unique_mz_calculation(self):
        spectra_mz = [
            np.array([1.0, 2.0, 5.0, 6.0, 10.0]),
            np.array([1.0, 3.0, 5.0, 8.0, 11.0, 15.0]),
            np.array([4.0, 7.0, 9.0]),
            np.array([10.0, 11.0, 12.0, 13.0, 14.0])
        ]

        mz_unique_result = spec_tools.union_mz(spectra_mz)

        expected_result = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0,
                                    10.0, 11.0, 12.0, 13.0, 14.0, 15.0])
        np.testing.assert_array_equal(mz_unique_result, expected_result)
