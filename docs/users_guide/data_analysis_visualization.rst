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


-----------------------
Chromatogram Histograms
-----------------------

.. code-block:: python

    MassSpectraAnalysis.save_spectra_hdf5('source_data.mzml', 'transformed_data.hd5')


Calculation and Visualization of Summed Mass Spectra
====================================================

:todo: 

.. code-block:: python


