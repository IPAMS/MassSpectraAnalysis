.. _installation:

==============================
Prerequisites and Installation
==============================

PyDataFitting is a Python 3 package. It requires a working and up to date Python 3 environment. It  was tested with Python 3.6. All other dependencies (Numpy, Pandas) will be installed by the setup script. 

.. note:: 
    The *applications* performing data fitting tasks are typically also available as packaged stand alone executables which do not need an external Python environment to run. This guide describes the installation of PyDataFitting into an Python environment which allows to use the individual modules of PyDataFitting from Python, e.g. in a  Jupyter Kernel or as part of an external Python program. 

.. note:: 
    This guide assumes that the user has basic familiarity with a text base shell on the operating system where Spectrum Eplorer is intended to be used.


Installation
============

PyDataFitting is currently not yet listed on `PyPi <https://pypi.org>`_.  Therefore, the `Git repository <http://team.ipams.uni-wuppertal.de/PTC/SpectrumExplorer.git>`_ on the IPAMS git server has to be cloned and the package has to be installed from source. 

.. note::
    If you are using an anaconda / miniconda environment, be sure to use an anaconda shell or activate the right conda environment in the shell respectively, before installing PyDataFitting. 

With git installed clone the repository to a local directory with your IPAMS git server credentials: 

.. code-block:: console

    git clone http://team.ipams.uni-wuppertal.de/PTC/PyDataFitting.git

The PyDataFitting package can conveniently be installed from the checked out local repository with `pip <http://https://pypi.org/project/pip/>`_. Move into the cloned directory and install with pip:

.. code-block:: console

    cd PyDataFitting
    pip install .

Alternatively, the install script in the cloned directory can be invoked directly:

.. code-block:: console

    cd PyDataFitting
    python setup.py install


.. note::
    With this installation method, changes in the cloned PyDataFitting directory are *not* immediately visible in the package system of Python. You have to repeat the installation to update the Python package system. However, ``pip`` allows to install packages as "editable" package with the ``-e`` switch. If a package is installed as editable package, pip creates links from the Python package system to the cloned directory, so that every change in the cloned directory is immediately visible for Python. 

    To install PyDataFitting in editable mode: 

    .. code-block:: console

        cd PyDataFitting
        pip install -e .

  