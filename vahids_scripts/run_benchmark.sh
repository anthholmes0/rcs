#!/usr/bin/env bash
set -euo pipefail

madx RCSV5S1.madx
gfortran -O2 -ffixed-line-length-none depol_madx.f -o depol_madx
./depol_madx
python calculate_imperfection_resonances.py \
  --twiss blue.twiss \
  --ggamma-start 0 \
  --ggamma-stop 60 \
  --ggamma-step 1 \
  --output python_imperfection_resonances.csv \
  --fortran-output Imp.dat
