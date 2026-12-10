import numpy as np
from pytao import Tao
import sys

# Get name of init file to use.

if(len(sys.argv) >= 2):
    view_init_name = sys.argv[1]
else:
    raise RuntimeError("Need to specify init file for viewing!!!")

# Get all relevant DA values, at various energies.
tao = Tao()

# Check new DA.
temp_str = "-init " + view_init_name + " -lat temp.bmad -noplot"
try:
    tao = Tao(temp_str)
except Exception as ex:
    print("Exception handled:", ex)

# Parse DA information
da_arr = tao.cmd("python da_aperture")
temp_arr = da_arr[0].split(";")
x_aperture = float(temp_arr[2])
temp_arr = da_arr[1].split(";")
y_aperture = float(temp_arr[3])

with open("output.txt", "a") as f:
    for i in range(len(da_arr)):
        f.write(da_arr[i])
        f.write("\n")
