.. _users_guide-data_analysis_visualization:

=====================================
Analysis and Visualization of MS Data
=====================================



Chromatograms (TIC and EIC)
===========================

------------------------------------------
Calculation and Filtering of Chromatograms
------------------------------------------


Total Ion Current (TIC)
-----------------------

A simple chromatogram (intensity / signal over time) of the *Total Ion Current* (TIC) of all spectra in a data source file (mzml or custom HDF5 formated, for example `source_data.h5`) can be generated with :py:func:`.chromatogram_tic`: 

.. code-block:: python

    chromatogram = MassSpectraAnalysis.chromatogram_tic('source_data.h5')

The result is a numpy array, with 

* first column as the *scan time*, 
* the second column the *total intensity* in the spectrum
* third column the *numerical IDs* spectra the TIC was calculated for


Extracted Ion Current Chromatograms (EIC)
-----------------------------------------

Similarly to TIC chromatograms, chromatograms of the summed signal in a defined mass range, the so called *Extracted Ion Current* (EIC), can be calculated with :py:func:`.chromatogram_extracted_ion_current`. The function takes the begin and the end of the mass range which should be extracted as additional parameters. For example, to calculate the EIC for a mass range between m/z 2700 and m/z 3000: 

.. code-block:: python 

    EIC_chromatogram = MassSpectraAnalysis.chromatogram_extracted_ion_current('source_data.h5', 2700, 3000)


Chromatogram Filtering
----------------------

Chromatograms can be filtered which means that samples are extracted from the chromatogram according to some conditions, and a new chromatogram object is constructed with the extracted samples. The function :py:func:`.filter_chromatogram` is able to filter chromatograms according to 

* sample indices,
* scan time ranges and 
* arbitrary conditions defined by a custom filtering function. 


Filtering by sample indices
...........................

Chromatograms can be filtered by selecting samples by their sample index. Given a chromatogram `chromatogram`, a simple list or array of indices can be used to select samples with the list passed as `indices` parameter to :py:func:`.filter_chromatogram`: 

.. code-block:: python 

    indices_to_select = [1, 2, 3, 10, 11, 12, 100, 101, 102, 150, 151]
    chroma_index_filtered = MassSpectraAnalysis.filter_chromatogram(chromatogram, indices=indices_to_select)

.. note::

    The index used here is **not** the spectrum identifer assigned to the individual spectra from the MS data files, but just the zero based index of the samples in the input chromatogram. To select samples by their spectrum identifier a custom filtering function has to be used. 


Filtering by time range
.......................

A scan time range can be selected from a chromatogram by passing a tuple of a start and a stop time as `time_range` parameter to :py:func:`.filter_chromatogram`:

.. code-block:: python 

    time_start = 100.0
    time_stop = 200.0
    time_filtered = MassSpectraAnalysis.filter_chromatogram(chromatogram, time_range=(time_start, time_stop))


Custom filtering functions
..........................

An arbitrary function can be used to select samples from a chromatogram. The filtering function takes a single chromatogram sample, which is an array of the form `[scan time, intensity, spectrum identifer]`, and returns `True` to select the sample and `False` to reject it. For example, a function which takes all samples with a scan time larger than 630 and an intensity between 7.8e5 and 8.2e5 would be

.. code-block:: python 

    def filter_function(chroma_sample) -> bool:
        if chroma_sample[0] > 630 and (7.8e5 <= chroma_sample[1] <= 8.2e5):
            return True
        else:
            return False

the application of the function is similar to the index and scan time range based filtering described above: 

.. code-block:: python 

    function_filtered = MassSpectraAnalysis.filter_chromatogram(chromatogram, filter_function=filter_function)


---------------------------------------
Saving and Loading of Chromatogram Data
---------------------------------------

Since the calculation and filtering of chromatograms can take significant times if the processed data set is large, chromatograms can be stored to disk and loaded back from disk in a simple way. The function :py:func:`.save_chromatogram` is used to save a chromatogram to disk, it takes the name of the file to save the chromatogram to as first argument and the chromatogram to save as second argument. To restore a chromatogram from disk, :py:func:`.load_chromatogram` requires only the file name of the chromatogram to restore: 

.. code-block:: python 

    # save a chromatogram: 
    MassSpectraAnalysis.save_chromatogram('tic_chromatogram', chromatogram)

    # read the chromatogram back from disk:
    chroma_read_back = MassSpectraAnalysis.load_chromatogram('tic_chromatogram')



-------------------------
Plotting of Chromatograms
-------------------------

Chromatograms can be plotted with :py:func:`.plot_chromatogram`. A simple plot of a TIC chromatogram can be performed with

.. code-block:: python

    # import matplotlib for image export:
    import matplotlib.pyplot as plt

    # calculate a tic chromatogram and plot it:
    chromatogram = ms.chromatogram_tic('11092022_ACNH2O_5050_PI10001.h5')
    MassSpectraAnalysis.plot_chromatogram(chromatogram, title='TIC Chromatogram')

    # save the plot as image file:
    plt.savefig('tic_chromatogram_plot.svg')

which results in a plot similar to 

.. image:: images/tic_chromatogram_plot.svg
    :width: 800
    :alt: Simple TIC chromatogram line plot


Multiple chromatograms can be plotted by passing them as tuple or list to :py:func:`.plot_chromatogram`. Additionally the labels for the plot legend can be set with the `labels` parameter: 

.. code-block:: python

    chromatogram = ms.chromatogram_tic('11092022_ACNH2O_5050_PI10001.h5')
    EIC_chromatogram = ms.chromatogram_extracted_ion_current('11092022_ACNH2O_5050_PI10001.h5', 2700, 3000)

    MassSpectraAnalysis.plot_chromatogram([chromatogram, EIC_chromatogram], 
                                        title='Chromatogram comparison', 
                                        labels = ['TIC', 'EIC (2700-3000)'])

    plt.savefig('comparison_chromatogram_plot.svg')

The result is a plot similar to 

.. image:: images/comparison_chromatogram_plot.svg
    :width: 800
    :alt: Comparison line plot of two chromatograms

-----------------------
Chromatogram Histograms
-----------------------

The intensity distribution of the samples in a chromatogram can be analyzed and visualized as histograms with :py:func:`.plot_histogram`. The function can read data from data files directly and extract the TIC chromatogram from the data file or a previously calculated, and often filtered or post-processed, chromatogram object can be passed to the function. 

A simple TIC histogram of a data file with 100 histogram bins can be achieved by

.. code-block:: python 

    MassSpectraAnalysis.plot_histogram('11092022_ACNH2O_5050_PI10001.h5', bins=100)

which yields a plot similar to 

.. image:: images/tic_histogram_1.svg
    :width: 800
    :alt: Simple TIC histogram of a HDF5 data file


For convenience, the scan time range can be selected with the `time_range` parameter and, as additionally check if the time range was selected correctly, a chromatogram plot can also be activated by `show_chromatogram`: 

.. code-block:: python 

    MassSpectraAnalysis.plot_histogram('11092022_ACNH2O_5050_PI10001.h5', 
                                       bins=100, show_chromatogram=True, time_range=(100, 300))

which yields a plot similar to 

.. image:: images/tic_histogram_2.svg
    :width: 800
    :alt: TIC histogram of a HDF5 data file with activated chromatogram plot and a selected scan time range



Similarly to the chromatogram plots described above, the histogram analysis can be performed for multiple chromatograms simultaneously by passing multiple chromatograms as tuple or list. Furthermore, the histogram bins can be freely defined as array of bin boundaries, for example as regular spaced vector between 0 and 1e6 generated by the `linspace` function of numpy: 

.. code-block:: python

    chroma_tic = MassSpectraAnalysis.chromatogram_tic('11092022_ACNH2O_5050_PI10001.h5')
    chroma_eic = MassSpectraAnalysis.chromatogram_extracted_ion_current('11092022_ACNH2O_5050_PI10001.h5', 2700, 3000)

    histogram_bins = np.linspace(0, 1e6, 100)

    MassSpectraAnalysis.plot_histogram([chroma_tic, chroma_eic], 
                                       labels=['TIC', 'EIC (2700-300)'], bins=histogram_bins, show_chromatogram=True)

This yields a plot similar to 

.. image:: images/chromatograms_histograms_1.svg
    :width: 800
    :alt: Histogram comparison of a TIC and an EIC chromatogram


Another example of a more complex chromatogram analysis would be the comparison of two extracted time segments of a longer chromatogram: 

.. code-block:: python

    chroma_tic = MassSpectraAnalysis.chromatogram_tic('11092022_ACNH2O_5050_PI10001.h5')
    segment_1 = MassSpectraAnalysis.filter_chromatogram(chroma_tic, time_range=(200, 300))
    segment_2 = MassSpectraAnalysis.filter_chromatogram(chroma_tic, time_range=(600, 700))

    bins = np.linspace(0, 1e6, 100)

    MassSpectraAnalysis.plot_histogram([segment_1, segment_2], bins=bins, show_chromatogram=True)


This yields a plot similar to 

.. image:: images/chromatograms_histograms_2.svg
    :width: 800
    :alt: Histogram comparison of two time segments of a chromatogram



Calculation and Visualization of Summed Mass Spectra
====================================================

:todo: 

.. code-block:: python


