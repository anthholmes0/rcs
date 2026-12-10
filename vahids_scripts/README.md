# Standalone imperfection spin-resonance benchmark

This directory is meant to be zipped and handed to a student as a small,
self-contained benchmark.  It compares a pure-Python implementation of the
DEPOL imperfection-resonance formula against the legacy Fortran program
`depol\\\_madx.f`.

The RCS is an electron machine, so the Python script defaults to

```text
G = 0.00115965218128
```

where `G` is the anomalous magnetic moment `a = (g-2)/2`.

## Files

* `RCSV5S1.madx`  
MAD-X input file.  It preserves the RCS lattice setup and replaces the old
100-pass loop with one deterministic misalignment/roll error realization.
It writes the DEPOL input table as `blue.twiss`.
* `depol\\\_madx.f`  
Legacy Fortran DEPOL source.
* `dep\\\_madx.in`  
Input deck read by `depol\\\_madx.f`.  It tells the Fortran code to read
`blue.twiss`, compute IE>0 imperfection resonances, and write `Imp.dat`.
* `calculate\\\_imperfection\\\_resonances.py`  
Standalone NumPy implementation of the same IE>0 imperfection formula.  It
reads a MAD-X TFS file directly and writes a CSV table.

## Prerequisites

Required for Python:

```bash
python -m pip install numpy
```

Required for the benchmark:

* MAD-X executable available as `madx`
* `gfortran`

## Run the benchmark

From this directory:

```bash
madx RCSV5S1.madx
gfortran -O2 -ffixed-line-length-none depol\\\_madx.f -o depol\\\_madx
./depol\\\_madx
python calculate\\\_imperfection\\\_resonances.py \\\\
  --twiss blue.twiss \\\\
  --ggamma-start 0 \\\\
  --ggamma-stop 60 \\\\
  --ggamma-step 1 \\\\
  --output python\\\_imperfection\\\_resonances.csv \\\\
  --fortran-output Imp.dat
```

The Python output CSV columns are:

```text
ggamma,gamma,real,imag,magnitude
```

Here `ggamma` is the spin tune `K = G\\\*gamma`.  For imperfection resonances the
resonance condition is `K = integer`, so the script defaults to integer
harmonics in the requested range.  The Fortran input `0, 60, 1, 1, 0,F,1`
effectively produces harmonics 1 through 60; the Python script mirrors that
behavior by omitting `K=0`.

## Change the scanned range

For integer imperfection resonances between `K=10` and `K=45`:

```bash
python calculate\\\_imperfection\\\_resonances.py \\\\
  --twiss blue.twiss \\\\
  --ggamma-start 10 \\\\
  --ggamma-stop 45 \\\\
  --output resonances\\\_10\\\_45.csv
```

For diagnostic non-integer samples of the same Fourier expression:

```bash
python calculate\\\_imperfection\\\_resonances.py \\\\
  --twiss blue.twiss \\\\
  --ggamma-start 10 \\\\
  --ggamma-stop 12 \\\\
  --ggamma-step 0.1 \\\\
  --mode grid \\\\
  --output resonances\\\_grid.csv
```

## Notes on expected agreement

The Python implementation keeps full double precision in the CSV.  The legacy
Fortran program prints real and imaginary strengths using fixed-width decimal
formats, so the printed `Imp.dat` values are rounded.  Compare agreement at the
precision available in `Imp.dat`, not at full Python output precision.

The MAD-X file applies the same error model from the old loop:

```text
DX   = 1.0e-4 \\\* TGAUSS(2)
DY   = 2.0e-4 \\\* TGAUSS(2)
DPSI = 2.0e-4 \\\* TGAUSS(2)
```

to `rbend` and `quadrupole` classes, then performs the same alternating SVD
orbit corrections before writing `blue.twiss`.

