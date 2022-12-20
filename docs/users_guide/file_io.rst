.. _users_guide-file_io:

=======================================
Processing and Writing of MS Data Files
=======================================

Currently MassSpectraAnalysis can handle two different file types: `MZML <https://en.wikipedia.org/wiki/Mass_spectrometry_data_format#mzML>`_ and `HDF5 <https://en.wikipedia.org/wiki/Hierarchical_Data_Format>`_ files.

MZML is an open, XML based format for the exchange of mass spectrometric data. HDF5 is a general purpose file format, which can contain arbitrary structured data fields. MassSpectraAnalysis uses HDF5 as container for a simple storage format for a series of mass spectra. The HDF5 format allows quick random access to the individual mass spectra and is comparably efficient in terms of file size. 

.. note:: 

    HDF5 is used as storage container by some MS vendors or other data analysis tools. Currently, MassSpectraAnalysis can only read and write its own custom data format to or from a HDF5 file.

Transformation of data from MZML to custom HDF5 format
======================================================

MS data in an MZML file can be written into an HDF5 file with :py:func:`.save_spectra_hdf5`. For example a mzml file `source_data.mzml` can be transformed to a HDF5 file `transformed_data.hd5` with: 

.. code-block:: python

    MassSpectraAnalysis.save_spectra_hdf5('source_data.mzml', 'transformed_data.hd5')


(Low Level) Processing mass spectrometric data in a data file
=============================================================

Mass spectrometric data in a MS data file can be processed and transformed by arbitrary, user defined, analysis functions. These functions generate a result from individual mass spectra which are sequentially provided to the analysis function. 

A mass spectrum is defined by an m/z vector ( ``mz`` ), an array of intensities for the individual m/z values ( ``intens`` ), the scan time ( ``scan_time`` ) which is the time of spectrum acquirement, typically within a chromatographic run and an numeric identifier ( ``identifier`` ) which is set for the individual spectrum by the data acquisition software of the mass spectrometer. 

A typical example of an mass spectrum analysis function would be: 

.. code-block:: python

    def an_analysis_function(mz: np.ndarray, intens: np.ndarray, scan_time: float, identifier: int) -> tuple:
    """
    Calculates an total intensity chromatogram sample for the given spectrum: Total intensity paired with scan time
    and identifier of the spectrum

    :param mz: Samples on m/z axis
    :param intens: Intensities for the individual m/z values
    :param scan_time: Scan Time for the individual spectrum
    :param identifier: Identifier (ID) of the spectrum
    :return: Tuple of scan time and total sum of all intensities in the spectrum
    """
    return scan_time, np.sum(intens), identifier

The generic low level processing function for MS data is :py:func:`.process_file`. It takes a MS data file and an analysis function to produce an array of results. For example, calling :py:func:`.process_file` with the function defined above

.. code-block:: python

    result = ms.process_file('11092022_ACNH2O_5050_PI10001.h5', analysis_fct=an_analysis_function)

could produce

.. code-block:: shell

    [[1.32579840e+01 0.00000000e+00 1.00000000e+00]
     [2.47369600e+01 0.00000000e+00 2.00000000e+00]
     [3.62019840e+01 0.00000000e+00 3.00000000e+00]
     [4.76669440e+01 0.00000000e+00 4.00000000e+00]
     [5.91399680e+01 0.00000000e+00 5.00000000e+00]
     [7.06069760e+01 0.00000000e+00 6.00000000e+00]
     [8.20720000e+01 0.00000000e+00 7.00000000e+00]
     [9.35379840e+01 6.02286000e+05 8.00000000e+00]
     [1.05008960e+02 5.36969000e+05 9.00000000e+00]
     [1.09274944e+02 5.41619000e+05 1.00000000e+01]
     [1.12741952e+02 5.22039000e+05 1.10000000e+01]]

a numpy array, with the first column the ``scan_time``, the second column the total intensity in the spectrum (sum of all intensities in the spectrum) and ``identifier`` as third column. 

Alternatively, the result can be returned as common list of the raw results of the analysis function: 

.. code-block:: python

    result = ms.process_file('11092022_ACNH2O_5050_PI10001.h5', analysis_fct=an_analysis_function, return_numpy=False)

produces

.. code-block:: shell

    [(13.257984, 0.0, 1),
     (24.73696, 0.0, 2),
     (36.201984, 0.0, 3),
     (47.666944, 0.0, 4),
     (59.139968, 0.0, 5),
     (70.606976, 0.0, 6),
     (82.072, 0.0, 7),
     (93.537984, 602286.0, 8),
     (105.00896, 536969.0, 9),
     (109.274944, 541619.0, 10),
     (112.741952, 522039.0, 11)]

----------------------------------------
Filtering / Selecting Spectra to Process
----------------------------------------

There are some options to filter or select which spectra should be processed by :py:func:`.process_file`. 

A range of scan times to process can be selected with ``time_range`` which takes a two element tuple with the start and stop time to process:

.. code-block:: python

    result = ms.process_file('11092022_ACNH2O_5050_PI10001.h5', time_range=(200, 250), analysis_fct=an_analysis_function)

produces

.. code-block:: shell

    [[2.02462976e+02 5.57023000e+05 3.60000000e+01]
     [2.06155968e+02 5.61126000e+05 3.70000000e+01]
     [2.09849984e+02 5.84307000e+05 3.80000000e+01]
     [2.13539968e+02 5.72565000e+05 3.90000000e+01]
     [2.17234944e+02 5.50653000e+05 4.00000000e+01]
     [2.20925952e+02 5.86638000e+05 4.10000000e+01]
     [2.24619968e+02 5.74052000e+05 4.20000000e+01]
     [2.28312960e+02 5.43913000e+05 4.30000000e+01]
     [2.32008000e+02 5.93847000e+05 4.40000000e+01]
     [2.35702976e+02 6.02724000e+05 4.50000000e+01]
     [2.39395968e+02 5.91346000e+05 4.60000000e+01]
     [2.43089984e+02 5.89185000e+05 4.70000000e+01]
     [2.46782976e+02 5.70234000e+05 4.80000000e+01]]

Similarly, spectra with individual identifiers can be selected with the ``identifiers`` parameter: 

.. code-block:: python

    selected_ids = [100, 110, 120]
    result = ms.process_file('11092022_ACNH2O_5050_PI10001.h5', 
                             identifiers= selected_ids, analysis_fct=an_analysis_function, return_numpy=False)

produces

.. code-block:: shell

    [(438.546944, 681899.0, 100), (475.470976, 703004.0, 110), (512.362944, 720877.0, 120)]

Both filtering options can also be combined, so that only spectra fulfilling both conditions are processed: 

.. code-block:: python

    selected_ids = [100, 110, 120]
    result = ms.process_file('11092022_ACNH2O_5050_PI10001.h5', 
                         identifiers= selected_ids, time_range = (400, 500),
                         analysis_fct=an_analysis_function, return_numpy=False)

.. code-block:: shell

    [(438.546944, 681899.0, 100), (475.470976, 703004.0, 110)]