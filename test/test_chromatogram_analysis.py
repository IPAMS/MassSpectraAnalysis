import unittest
import os

import numpy as np
import numpy.testing as np_test
import matplotlib.pyplot as plt
import MassSpectraAnalysis.chromatogram_analysis as chroma_analysis
import MassSpectraAnalysis.ms_basic_processing as ms_processing
import MassSpectraAnalysis.spectrum_tools as spec_tools


class TestTICChromatogramAnalysis(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        file_base_path = os.path.join('test', 'test_data_files')
        cls.mzml_droplet = os.path.join(file_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.mzML.gz')
        cls.hdf5_bruker = os.path.join(file_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.h5')
        cls.hdf5_sciex = os.path.join(file_base_path, 'sciex', "RF_only_mode_CE_5.h5")
        cls.test_result_path = os.path.join('test', 'test_results')

    def test_chromatogram_filtering(self):
        chromatogram = chroma_analysis.chromatogram_tic(self.mzml_droplet)
        np_test.assert_array_equal(chromatogram.shape, [177, 3])

        # identifier based filtering:
        indices = [0, 1, 2, 3, 10, 11, 12, 100, 101, 102, 150, 151]
        index_filtered = chroma_analysis.filter_chromatogram(chromatogram, indices=indices)
        np_test.assert_array_equal(index_filtered.shape, [12, 3])
        np_test.assert_array_equal(index_filtered[7], [442.24096, 694279.0, 100])

        # time based filtering:
        time_start = 100.0
        time_stop = 200.0
        time_filtered = chroma_analysis.filter_chromatogram(chromatogram, time_range=(time_start, time_stop))
        np_test.assert_array_equal(time_filtered.shape, [27, 3])

        for sample in time_filtered[:, 0]:
            self.assertTrue(time_start <= sample <= time_stop)

        # identifier and time based filtering:
        index_and_time_filtered = chroma_analysis.filter_chromatogram(chromatogram, indices=indices,
                                                                      time_range=(time_start, time_stop))
        np_test.assert_array_equal(index_and_time_filtered.shape, [3, 3])

        for sample in index_and_time_filtered[:, 0]:
            self.assertTrue(time_start <= sample <= time_stop)

        # function based filtering:

        def filter_function(chroma_slice) -> bool:
            if chroma_slice[0] > 630 and (7.8e5 <= chroma_slice[1] <= 8.2e5):
                return True
            else:
                return False

        function_filtered = chroma_analysis.filter_chromatogram(chromatogram, filter_function=filter_function)
        np_test.assert_array_equal(function_filtered.shape, [11, 3])

        for sample in function_filtered[:, 0]:
            self.assertTrue(sample > 630)

        for sample in function_filtered[:, 1]:
            self.assertTrue(7.8e5 <= sample <= 8.2e5)

    def test_chromatogram_saving_and_reading(self):
        chromatogram = chroma_analysis.chromatogram_tic(self.mzml_droplet)

        chromatogram_file_path = os.path.join(self.test_result_path, 'test_chromatogram')
        chroma_analysis.save_chromatogram(chromatogram_file_path, chromatogram)
        read_chromatogram = chroma_analysis.load_chromatogram(chromatogram_file_path)

        np_test.assert_array_equal(chromatogram, read_chromatogram)

    def test_simple_intensity_histogram_from_mzml(self):

        chroma_analysis.plot_histogram(self.mzml_droplet,
                                       title='Full Histogram from MZML')
        plt.savefig(os.path.join(self.test_result_path,  'full_histogram_mzml.pdf'))

    def test_full_intensity_histogram_from_mzml(self):

        chroma_analysis.plot_histogram(self.mzml_droplet,
                                       show_chromatogram=True,
                                       title='Full Histogram from MZML with chromatography plot')
        plt.savefig(os.path.join(self.test_result_path, 'full_histogram_mzml_with_chromatography.pdf'))

    def test_time_filtered_intensity_histogram_from_mzml(self):

        chroma_analysis.plot_histogram(self.mzml_droplet, time_range=(100, 200),
                                       title='Time Range Filtered from MZML')
        plt.savefig(os.path.join(self.test_result_path, 'histogram_mzml_time_range_filtered.pdf'))

    def test_simple_intensity_histogram_from_chromatogram(self):

        chromatogram = ms_processing.process_file(self.mzml_droplet,
                                                  analysis_fct=spec_tools.spectrum_intensity_chromatogram)
        chroma_analysis.plot_histogram(chromatogram,
                                       title='Full Histogram from Chromatogram')
        plt.savefig(os.path.join(self.test_result_path, 'full_histogram_chromatogram.pdf'))

    def test_time_filtered_intensity_histogram_from_chromatogram(self):

        chromatogram = ms_processing.process_file(self.mzml_droplet,
                                                  analysis_fct=spec_tools.spectrum_intensity_chromatogram)
        chroma_analysis.plot_histogram(chromatogram, time_range=(100, 200),
                                       show_chromatogram=True,
                                       title='Time Filtered Histogram from Chromatogram')
        plt.savefig(os.path.join(self.test_result_path, 'histogram_chromatogram_time_range_filtered.pdf'))

    def test_index_filtered_intensity_histogram_from_chromatogram(self):

        chromatogram = ms_processing.process_file(self.mzml_droplet,
                                                  analysis_fct=spec_tools.spectrum_intensity_chromatogram)
        chroma_analysis.plot_histogram(chromatogram, indices=(10, 20, 30, 40),
                                       show_chromatogram=True,
                                       title='Index Filtered Histogram from Chromatogram')
        plt.savefig(os.path.join(self.test_result_path, 'histogram_chromatogram_index_filtered.pdf'))

    def test_tic_chromatogram_plot(self):
        tic_chromatogram_sciex = chroma_analysis.chromatogram_tic(self.hdf5_sciex)
        tic_chromatogram_bruker = chroma_analysis.chromatogram_tic(self.hdf5_bruker)
        ax, fig = chroma_analysis.plot_chromatogram( tic_chromatogram_sciex, title='TIC Chromatogram', plot_backend='matplotlib')
        fig.savefig(os.path.join(self.test_result_path, 'tic_chromatogram.pdf'))

        plot = chroma_analysis.plot_chromatogram([tic_chromatogram_sciex, tic_chromatogram_bruker],
                                                 labels=['Sciex', 'Bruker'],
                                                 title='TIC Chromatogram', plot_backend='plotly')
        plot.show()


class TestEICChromatogramAnalysis(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        mzml_base_path = os.path.join('test', 'test_data_files')
        cls.mzml_droplet = os.path.join(mzml_base_path, 'Bruker_MSn_uniform_11092022_ACNH2O_5050_PI10001.mzML.gz')
        cls.test_result_path = os.path.join('test', 'test_results')

    def test_eic_chromatogram_calculation(self):
        with self.assertRaises(ValueError):
            chromatogram_low = chroma_analysis.chromatogram_extracted_ion_current(self.mzml_droplet, 2000, 2700)

        #chromatogram_low = chroma_analysis.chromatogram_extracted_ion_current(self.mzml_droplet, 2000, 2700)
        #np_test.assert_array_equal(chromatogram_low.shape, [177, 3])

        #chromatogram_high = chroma_analysis.chromatogram_extracted_ion_current(self.mzml_droplet, 2700, 3000)
        #np_test.assert_array_equal(chromatogram_high.shape, [177, 3])

        #bins = np.linspace(0, 1e6, 200)
        #chroma_analysis.plot_histogram([chromatogram_low, chromatogram_high], show_chromatogram=True,
        #                               title='EIC Chromatograms', bins=bins)
        #plt.savefig(os.path.join(self.test_result_path, 'eic_chromatograms_histograms.pdf'))

        #chroma_analysis.plot_chromatogram([chromatogram_low, chromatogram_high],
        #                                  labels=['low', 'high'], title='EIC Chromatograms')
        #plt.savefig(os.path.join(self.test_result_path, 'eic_chromatograms_plot.pdf'))

        #chroma_analysis.plot_chromatogram([chromatogram_low, chromatogram_high], time_range=(200, 500),
        #                                  labels=['low', 'high'], title='EIC Chromatograms')
        #plt.savefig(os.path.join(self.test_result_path, 'eic_chromatograms_plot_time_range.pdf'))