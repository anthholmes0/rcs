import numpy as np
import scipy.constants
from pytao import Tao
import sys

# Constants
pi = scipy.constants.pi
m_e = scipy.constants.m_e
clight = scipy.constants.c
e = scipy.constants.e
G = scipy.constants.physical_constants["electron mag. mom. anomaly"][0]

# Get command line inputs
if(len(sys.argv) >= 2):
    lat_name = sys.argv[1]
else:
    raise RuntimeError("Need to specify lattice file!!!")

infile_name = "bmad.twiss"

# Range of k = G*gamma values
# JUst match old bIm.dat format from depol
k_min = 1
k_max = 45

# Generate bmad.twiss
# tao = Tao()

# Start up pytao with correct lattice.
temp_str = "-lat " + lat_name + " -noplot"
print(temp_str)
try:
    tao = Tao(temp_str)
except Exception as ex:
    print("Exception handled:", ex)

# Set up alias to make things go more smoothly
temp_str = "alias first_half show -write bmad.twiss lat beginning:end -att l -att ang -att beta_a -att alpha_a -att beta_b -att alpha_b"
try:
    tao.cmd(temp_str)
except Exception as ex:
    print("Exception handled:", ex)

# Print out results
try:
    tao.cmd("first_half -att phi_b/(2*pi) -att orbit_y -att k1*l -att k2*l -att h1 -att h2 -att orbit_x -att orbit_px -att orbit_py")
except Exception as ex:
    print("Exception handled:", ex)

tao.cmd("exit")

# Read in bmad.twiss
with open(infile_name) as f:
    lines = f.readlines()
    num_lines = len(lines)
    num_ele = 0

    ang = np.zeros(num_lines)  # Bend angle
    rho = np.zeros(num_lines)  # Bend radius; use 0 to denote infinity
    length = np.zeros(num_lines)  # Element length
    z = np.zeros(num_lines)  # Vertical orbit (at element end)
    zp = np.zeros(num_lines)  # Vertical orbit derivative (at element end)
    zpp = np.zeros(num_lines)  # Vertical orbit 2nd derivative (over length of element)
    theta_tot = np.zeros(num_lines)  # Orientation of the element (end)

    for i in range(num_lines):
        values = lines[i].split()
        if(values[0].isdigit()):
            if(values[5] != "---"):
                length[num_ele] = float(values[5])
            if(values[6] != "---"):
                ang[num_ele] = abs(float(values[6]))            # MAKING THIS POSITIVE
            if(values[12] != "---"):
                z[num_ele] = float(values[12])
            if(values[19] != "---"):
                zp[num_ele] = float(values[19])
 
            if(num_ele>0):
                theta_tot[num_ele] = theta_tot[num_ele-1] + ang[num_ele]
            if(num_ele>0 and length[num_ele]>0):
                zpp[num_ele] = (zp[num_ele] - zp[num_ele-1])/length[num_ele]
            if(ang[num_ele] != 0):
                rho[num_ele] = length[num_ele]/ang[num_ele]

            num_ele = num_ele + 1

# Make arrays of real and imaginary resonance strengths.
eps_real = np.zeros(k_max - k_min + 1)
eps_imag = np.zeros(k_max - k_min + 1)


with open("bIm.dat", "w") as f:
    for i in range(4):
        f.write("Header line\n")

    f.write("\n")        
    f.write("RESONANCE\tGAMMA\tEPSR\tEPSI\tWIDTH\n")

    # Scan range of k values we will sample
    for k in range(k_min, k_max+1):
        gamma_rel = k/G
        # Loop over elements; ignore "beginning", since zero length
        # and makes the subtraction of initial vs final coordinates easier
        for i in range(1, num_ele):
            if(rho[i] != 0):
                eps_real[k-k_min] = eps_real[k-k_min] - 1./(2.*pi)\
                        *(1. + G*gamma_rel - G*(gamma_rel-1.)/k)\
                        *zpp[i]*rho[i]/k*(np.sin(k*theta_tot[i])\
                        - np.sin(k*theta_tot[i-1]))\
                        - 1./(2.*pi)*(1+G)/rho[i]\
                        *(z[i-1]*np.sin(k*theta_tot[i-1])\
                        - z[i]*np.sin(k*theta_tot[i]))
                eps_imag[k-k_min] = eps_imag[k-k_min] + 1./(2.*pi)\
                        *(1. + G*gamma_rel - G*(gamma_rel-1.)/k)\
                        *zpp[i]*rho[i]/k*(np.cos(k*theta_tot[i])\
                        - np.cos(k*theta_tot[i-1]))\
                        + 1./(2.*pi)*(1+G)/rho[i]\
                        *(z[i-1]*np.cos(k*theta_tot[i-1])\
                        - z[i]*np.cos(k*theta_tot[i]))
            else:
                eps_real[k-k_min] = eps_real[k-k_min] - 1./(2.*pi)\
                        *(1. + G*gamma_rel - G*(gamma_rel-1.)/k)\
                        *zpp[i]*length[i]*np.cos(k*theta_tot[i])
                eps_imag[k-k_min] = eps_imag[k-k_min] - 1./(2.*pi)\
                        *(1. + G*gamma_rel - G*(gamma_rel-1.)/k)\
                        *zpp[i]*length[i]*np.sin(k*theta_tot[i])

        f.write("\t")
        f.write(str(k))
        f.write("\t")
        f.write(str(gamma_rel))
        f.write("\t")
        f.write(str(eps_real[k-k_min]))
        f.write("\t")
        f.write(str(eps_imag[k-k_min]))
        f.write("\t")
        f.write(str(np.sqrt(eps_real[k-k_min]**2. + eps_imag[k-k_min]**2.)))
        f.write("\n")
