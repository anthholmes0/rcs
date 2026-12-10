import numpy as np
import math
import subprocess
import sys
#from matplotlib import pyplot as plt

# Get command line inputs
if(len(sys.argv) >= 5):
    lat_name = sys.argv[1]
    tune_x = sys.argv[2]
    tune_y = sys.argv[3]
    view_init_name = sys.argv[4]
    print(lat_name, tune_x, tune_y)
else:
    raise RuntimeError("Need to specify lattice file, and nominal tunes, and init file for viewing!!!")


# Create various bad lattices to see how well we correct them.
num_seeds = 10
s_offset = 200

infile_base = "startup_bpm_err_seeded_"
infile_extension = ".txt"
infile_old = "startup_bpm_err_seeded.txt"

outfile_base = "err_lat_seed_"
outfile_extenstion = ".bmad"
outfile_old = "temp.bmad"

# For now, just hardcode ideal lattice DA.
with open("output.txt", "w") as f:

    f.write("1;1;     0.004125;   0.000000")
    f.write("\n")                         
    f.write("1;2;     0.004046;   0.001554")
    f.write("\n")                         
    f.write("1;3;     0.004067;   0.003492")
    f.write("\n")                         
    f.write("1;4;     0.002803;   0.004560")
    f.write("\n")                         
    f.write("1;5;     0.001295;   0.004709")
    f.write("\n")                         
    f.write("1;6;     0.000000;   0.004799")
    f.write("\n")                         
    f.write("1;7;    -0.001255;   0.004564")
    f.write("\n")                         
    f.write("1;8;    -0.002652;   0.004314")
    f.write("\n")                         
    f.write("1;9;    -0.003859;   0.003313")
    f.write("\n")                         
    f.write("1;10;   -0.004291;   0.001648")
    f.write("\n")                         
    f.write("1;11;   -0.004254;   0.000000")
    f.write("\n")                         
    f.write("2;1;     0.002965;   0.000000")
    f.write("\n")                         
    f.write("2;2;     0.002908;   0.001529")
    f.write("\n")                         
    f.write("2;3;     0.002773;   0.003261")
    f.write("\n")                         
    f.write("2;4;     0.002015;   0.004489")
    f.write("\n")                         
    f.write("2;5;     0.000945;   0.004707")
    f.write("\n")                         
    f.write("2;6;     0.000000;   0.004724")
    f.write("\n")                         
    f.write("2;7;    -0.000945;   0.004707")
    f.write("\n")                         
    f.write("2;8;    -0.002015;   0.004489")
    f.write("\n")                         
    f.write("2;9;    -0.002623;   0.003085")
    f.write("\n")                         
    f.write("2;10;   -0.002908;   0.001529")
    f.write("\n")                         
    f.write("2;11;   -0.003057;   0.000000")
    f.write("\n")                         
    f.write("3;1;     0.001760;   0.000000")
    f.write("\n")                         
    f.write("3;2;     0.001727;   0.001505")
    f.write("\n")                         
    f.write("3;3;     0.001736;   0.003384")
    f.write("\n")                         
    f.write("3;4;     0.001261;   0.004658")
    f.write("\n")                         
    f.write("3;5;     0.000561;   0.004633")
    f.write("\n")                         
    f.write("3;6;     0.000000;   0.004650")
    f.write("\n")                         
    f.write("3;7;    -0.000561;   0.004633")
    f.write("\n")                         
    f.write("3;8;    -0.001067;   0.003941")
    f.write("\n")                         
    f.write("3;9;    -0.001469;   0.002863")
    f.write("\n")                         
    f.write("3;10;   -0.001622;   0.001414")
    f.write("\n")                         
    f.write("3;11;   -0.001650;   0.000000")
    f.write("\n")                       

for s in range(num_seeds):

    # Create new filenames to input errors save data.
    infile = infile_base + str(s+s_offset) + infile_extension
    outfile = outfile_base + str(s+s_offset) + outfile_extenstion

    # Remove old output file
    subprocess.run(["rm", outfile_old])

    # Run corrections on a given random seed.
    subprocess.run(["cp", infile, infile_old])
    subprocess.run(["python", "do_full_correction_custom_corrector_limits_ignore_septum.py", lat_name, tune_x, tune_y])

    # Check new DA.
    subprocess.run(["python", "get_full_da_custom.py", view_init_name])

    # Move output file somewhere safe.
    subprocess.run(["mv", outfile_old, outfile])
