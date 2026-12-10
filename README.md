
<div class="markdown-body">

# Lattice Correction and Orbit Analysis 

This is an overview of how to use the scripts in this directory to produce and analyze corrected lattices.

## Structure of the Directory

**rcs**

Primary working directory. Scripts are run from here.

- **lattice_files**

	- Contains the original (not misaligned/corrected) lattice files.
	
- **orbit_correction**

	- Contains scripts used to do lattice correction and analysis.

	- Also contains files used by these scripts and plotting scripts.

	- **corrected_lattices**

		- Output directory for corrected lattices produced by ```correct_multiple.py```

	- **corrected_lattice_data**

		- Output directory for lattice analyses produced by `analyze_multiple.py`

## Default Params

Default parameters can be set in `default_params.json` and are shared across all the scripts.
It is best practice to use this file for setting parameters; however, it is possible to use CL arguments to
override the default parameters. This is useful mostly for quick testing.

The notable parameters are:

| Group   | Name         | Description |
|---------|--------------|-------------|
| tao     | init         | Sets variables and data used by Tao for doing corrections |
|         | plot         | Plot file used by Tao if plotting is enabled |
|         | misalignment | Call file used by Tao to initially misalign the lattice |
| lattice | base         | Lattice file (base name) to misalign and correct or analyze |
| config  | bpm          | Which BPMs Tao will use in doing the correction |
|         | init, step   | List splices `[init::step]` for the horizontal/vertical BPMs |
|         | cor          | Which Correctors Tao will use in doing the correction |
|         | init, step   | List splices `[init::step]` for the horizontal/vertical Correctors |
|         | tag          | Description of BPM/Corrector configuration |
| output  | tag          | Appended to the lattice base name when writing out corrected lattices. Defaults to config tag if blank. |
|         | csv          | Name of the csv file created by `analyze_multiple.py`. Defaults to output tag if blank. |
| flags   | verbose      | Print output to CL? |
|         | plot         | Create Tao plot? |
|         | pause        | Pause at the end of lattice correction? (to take screenshots etc) |
|         | write        | Write corrected lattices? |
| seeds   | init         | Which random seed value to begin with |
|         | num          | How many lattices to correct or analyze |
|         | default      | Used by `correct_lattice.py` when run directly and no seed is passed as a CL argument |
| tunes   | x, y         | Target horizontal/vertical tune |
| chroms  | x, y         | Target horizontal/vertical chrom |

## Lattice Correction and Analysis

If all default params are set as desired, one can simply run (from the rcs directory)

```
python orbit_correction/correct_multiple.py && python orbit_correction/analyze_multiple.py
```

in the command line to produce a set of corrected lattices and a csv file containing an analysis of the corrected closed orbits/optics.

The written lattice files have the format `{lattice_base}_{output_tag}_{seed}.bmad` and are placed into the lattice output directory.
The csv file has the format `{output_csv}.csv` and is placed into the data output directory (no lattice base name unless set using a custom csv tag).

A detailed description of the lattice correction and analysis is given below.

### Lattice Correction

The script `correct_multiple.py` is used for creating sets of corrected lattices using some BPM/Corrector configuration.
It essentially is a wrapper of `correct_lattice.py` (which can be run standalone for testing). 

Notable functions defined in `correct_lattice.py` are 

| Function | Description |
|----------|-------------|
| init_tao | Initializes a Tao object and sets the random seed and target tunes/chroms |
| misalign_lattice | Sets the lattice geometry to open and calls the misalignment file |
| set_bpm_config | Uses the default params to set which BPMs the optimizer will use |
| set_cor_config | Uses the default params to set which Correctors the optimizer will use 
| correct_orbit | Performs a closed orbit optimization using Tao's `lm` optimizer |
| correct_tunes | Performs a tune optimization |
| correct_chrom | Performs a chrom optimization |
| full_correction | Optimizes for the orbit, tunes, and chroms simultaneously |
| correct | Defines which corrections to perform and in what order |
| write_lattice | Writes the corrected lattice file |

These are imported as a library into `correct_multiple.py`. For each seed in the range [init_seed, init_seed + num_seeds],
`correct_multiple.py` initializes the Tao object using `init_tao()`, calls the `correct()` function on the Tao object, and then 
writes the corrected lattice using `write_lattice()` (if the write flag is set to True) with the format
`{output_lat_dir}/{lattice_base}_{output_tag}_{seed}.bmad`. Note that `output_tag` defaults to `config_tag` if left as the empty string.

> Note: the `full_correction()` function in `correct_lattice.py` was found to occasionally mess up the orbit and is no longer being used
in the `correct()` function. It may be simply a matter of adjusting the weights to make the optimizer more balanced.

Default parameters can be overwritten using CL flags. These are

| Flag | Description |
|------|-------------|
| -l | Lattice file (full path) |
| -o | Output tag |
| -s | Initial seed |
| -n | Number of seeds |
| -verbose/-quiet | Set CL output on/off |
| -plot/-noplot | Set Tao plot on/off |
| -pause/-nopause | Set pause after correction on/off |
| -write/-nowrite | Set write corrected lattice on/off |

> Note: The seed 0 should be avoided except for testing, as BMAD will set the 'true' random seed based on the system clock in this case.
The default seed is set to 0, which gets used by `correct_lattice.py` if no seed is passed as a CL argument. This is because running
`correct_lattice.py` standalone is usually for testing, and the reproducibility is less of a concern.

### Lattice Analysis

The script `analyze_multiple.py` creates a csv file with an analysis of the closed orbit and optics of a set of corrected lattices.
It is designed to be used in conjunction with `correct_multiple.py`. In a similar fashion, `analyze_multiple.py` imports `analyze_lattice.py`
as a library to use it's functions.

The notable functions in `analyze_lattice.py` are

| Name | Description |
|------|-------------|
| init_tao | Initializes a Tao object |
| analyze_orbit | Finds the orbit rms and max in each plane |
| analyze_optics | Finds the lattice tunes and chroms |
| analyze | Wrapper for analyze_orbit and analyze_optics |

> Note: There is also an unused `analyze_polarization()` function, but this never gave polarization values in line with the results of the
spin tracking simulations, so it was discarded.

Unlike `correct_lattice.py`, which writes out a lattice file, `analyze_lattice.py` produces no output.
It can be run standalone for testing with verbosity enabled.

For each seed in the range [init_seed, init_seed + num_seeds], `analyze_multiple.py` initializes the Tao object using `init_tao()` and
calls the `analyze()` function to get the lattice analysis. These are aggregated into a numpy array, from which the mean and standard 
deviation of each value is found. The individual analyses, means, standard deviations and targets are written into a csv file with the format 
`{output_data_dir}/{output_csv}.csv`.

> Note: `output_csv` defaults to `output_tag` if left as the empty string, and `output_tag` defaults to `config_tag` if left as the empty string.

While CL arguements can be used to override the default parameters, this is generally not recommended. If one does wish to do so, they are

| Flag | Description |
|------|-------------|
| -l | Lattice file/output tag `{lattice_base}_{output_tag}` |
| -i | Output tag appended to corrected lattices' base name, here treated as an "input" tag |
| -o | CSV outfile base name |
| -s | Initial seed |
| -n | Number of seeds |
| -verbose/-quiet | Set CL output on/off |
| -write/-nowrite | Set CSV output on/off |

## Plotting



</div>