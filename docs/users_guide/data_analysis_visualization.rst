.. _users_guide-data_analysis_visualization:

=====================================
Analysis and Visualization of MS Data
=====================================



Chromatograms (TIC and EIC)
===========================

------------------------------------------
Calculation and Filtering of Chromatograms
------------------------------------------


Total Ion Current
-----------------

A simple chromatogram (intensity / signal over time) of the *Total Ion Current* (TIC) of all spectra in a data source file (mzml or custom HDF5 formated, for example `source_data.h5`) can be generated with :py:func:`.chromatogram_tic`: 

.. code-block:: python

    chromatogram = MassSpectraAnalysis.chromatogram_tic('source_data.h5')

The result is a numpy array, with 

* first column as the *scan time*, 
* the second column the *total intensity* in the spectrum
* third column the *numerical IDs* spectra the TIC was calculated for


Extracted Ion Current Chromatograms
-----------------------------------

Similarly to TIC chromatograms, chromatograms of the summed signal in a defined mass range, the so called *Extracted Ion Current* (EIC), can be calculated with :py:func:`.chromatogram_extracted_ion_current`. The function takes the begin and the end of the mass range which should be extracted as additional parameters. For example, to calculate the EIC for a mass range between m/z 2700 and m/z 3000: 

.. code-block:: python 

    EIC_chromatogram = MassSpectraAnalysis.chromatogram_extracted_ion_current('source_data.h5', 2700, 3000)


---------------------------------------
Saving and Loading of Chromatogram Data
---------------------------------------

------------------------------
Visualization of Chromatograms
------------------------------

-----------------------
Chromatogram Histograms
-----------------------

.. code-block:: python

    MassSpectraAnalysis.save_spectra_hdf5('source_data.mzml', 'transformed_data.hd5')


Calculation and Visualization of Summed Mass Spectra
====================================================

:todo: 

.. code-block:: python


