import numpy as np
import h5py
import MassSpectraAnalysis.spectrum_tools as spec_tools


def save_synthetic_hdf5(hdf5_file_path: str, data, compression='gzip'):

	with h5py.File(hdf5_file_path, "w") as h5f:

		hdf5_index = 0
		spectra_group = h5f.create_group('spectra')
		union_mz = None

		for spectrum in data:
			spectrum_group = spectra_group.create_group(str(hdf5_index))
			spectrum_group.attrs['id'] = spectrum['id']
			hdf5_index += 1

			spectrum_group.create_dataset('intensity', data=spectrum['intens'], compression=compression)
			spectrum_group.create_dataset('mz', data=spectrum['mz'], compression=compression)

		scan_times = [spec['scan_time'] for spec in data]
		mz_vector = [np.array(spec['mz']) for spec in data]
		union_mz = spec_tools.union_mz(mz_vector)

		# write additional hdf5 parameter:
		h5f.attrs['uniform_spectra'] = False
		h5f.create_dataset('union_mz', data=union_mz)
		h5f.create_dataset("scan times", data=scan_times)