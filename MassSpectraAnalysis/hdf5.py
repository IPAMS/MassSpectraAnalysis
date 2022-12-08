import h5py
import numpy as np
import MassSpectraAnalysis.ms_basic_processing as ms_proc

def save_spectra_hdf5(mzml_file_path, hdf5_file_path):

	mz = ms_proc.process_mzml(mzml_file_path, analysis_fct=ms_proc.spectrum_mz, indices=[1])[0]
	spectra = ms_proc.process_mzml(mzml_file_path, analysis_fct=ms_proc.spectrum_intensities_with_metadata,
	                               return_numpy=False)
	scan_times = [sp[0] for sp in spectra]
	ids = [sp[1] for sp in spectra]
	intens = np.array([sp[2] for sp in spectra])

	with h5py.File(hdf5_file_path, "w") as h5f:
		h5f.create_dataset("mz", data=mz)
		h5f.create_dataset("ids", data=ids)
		h5f.create_dataset("scan times", data=scan_times)
		h5f.create_dataset("intensity", data=intens, compression="gzip")




class Reader(object):

	def __init__(self):
		pass

	def __next__(self):
		pass

	def __getitem__(self, identifier):
		pass

	def __enter__(self):
		pass

	def __exit__(self, exc_type, exc_val, exc_tb):
		pass

