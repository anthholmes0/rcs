import sys
import json
import numpy as np
from pytao import Tao
import scipy.constants

# Returns initialized Tao object
def init_tao(lattice_file_, seed, verbose=True):
    
    # Use correction init file (just to get the chrom model values)
    with open("orbit_correction/default_params.json") as file:
        init_file_ = json.load(file)["tao"]["init"]
        
    if verbose:
        print("Initializing Tao")
        print(f"  Init File:\t{init_file_}")
        print(f"  Lattice File:\t{lattice_file_}")
        print()
    
    # Initialized Tao Object
    tao = Tao(
        init_file = init_file_,
        lattice_file = lattice_file_,
        noplot = True
    )
    
    # Bootleg method to get BPM offsets used during correction - NOTE: this hardcodes the size of the bpm/quad offsets from the misalignment file
    #tao.cmd("set calc off")
    #tao.cmd(f"set global random_seed = {seed}")
    #tao.cmd("change ele sbend::* x_offset 0.0*ran_gauss(2.5)")       # In order to get the same random values, set the seed
    #tao.cmd("change ele sbend::* y_offset 0.0*ran_gauss(2.5)")       # and call the same number of ran_gauss() calls
    #tao.cmd("change ele sbend::* roll 0.0*ran_gauss(2.5)")           # just with a factor of 0.0 to not actually change anything
    #tao.cmd("change ele quadrupole::* x_offset 0.0*ran_gauss(2.5)")
    #tao.cmd("change ele quadrupole::* y_offset 0.0*ran_gauss(2.5)")
    #tao.cmd("change ele quadrupole::* tilt 0.0*ran_gauss(2.5)")
    #tao.cmd("change ele sextupole::* x_offset 0.0*ran_gauss(2.5)")
    #tao.cmd("change ele sextupole::* y_offset 0.0*ran_gauss(2.5)")
    #tao.cmd("change ele sextupole::* tilt 0.0*ran_gauss(2.5)")
    #tao.cmd("change ele cor* x_offset 0.0*ran_gauss(2.5)")
    #tao.cmd("change ele cor* y_offset 0.0*ran_gauss(2.5)")
    #tao.cmd("change ele cor* tilt 0.0*ran_gauss(2.5)")               # Then actually set the bpm meas values the same as in the misalignment file
    #tao.cmd("set dat orbit.x[:]|meas = ele::quadrupole::*[x_offset]|model + 1.0e-4*ran_gauss(2.5)")
    #tao.cmd("set dat orbit.y[:]|meas = ele::quadrupole::*[y_offset]|model + 1.0e-4*ran_gauss(2.5)")
    #tao.cmd("set calc on")
    
    return tao

# Orbit RMS
def analyze_orbit(tao, verbose):
    
    if verbose:
        print("Analyzing Orbit")
    
    orbit_x_data = 1000. * tao.lat_list("monitor::*", "orbit.vec.1")
    orbit_x_rms = np.sqrt(np.mean(orbit_x_data ** 2))
    
    #orbit_x_data = 1000. * tao.lat_list("*", "orbit.vec.1") # use the full lattice in case there's a max not at a bpm
    orbit_x_max = np.max(orbit_x_data)
    
    orbit_y_data = 1000. * tao.lat_list("monitor::*", "orbit.vec.3")
    orbit_y_rms = np.sqrt(np.mean(orbit_y_data ** 2))
    
    #orbit_y_data = 1000. * tao.lat_list("*", "orbit.vec.3") # use the full lattice in case there's a max not at a bpm
    orbit_y_max = np.max(orbit_y_data)
    
    return orbit_x_rms, orbit_y_rms, orbit_x_max, orbit_y_max
    
# Tunes/Chroms
def analyze_optics(tao, verbose):
    
    if verbose:
        print("Analyzing Optics")
    
    tune_x = tao.lat_list("END", "ele.a.phi")[0] / (2.0 * np.pi)
    tune_y = tao.lat_list("END", "ele.b.phi")[0] / (2.0 * np.pi)
    
    _, chrom_x_str, chrom_y_str = tao.cmd("pipe data_parameter chrom model_value")[0].split(';')
    chrom_x = float(chrom_x_str)
    chrom_y = float(chrom_y_str)
    
    return tune_x, tune_y, chrom_x, chrom_y

# Polarization
'''
def analyze_polarization(tao, k_min, k_max, G, alpha, verbose):
    
    if verbose:
        print("Analyzing Polarization")
    
    # Full Expression - DIPOLES/QUADS ONLY
    
    # Keys / Lengths of all the elements
    keys = tao.lat_list("*", "ele.key")
    lens = tao.lat_list("*", "ele.l")
    num_eles = len(lens)
    
    # Downstream orbit y, y'
    y = tao.lat_list("*", "orbit.vec.3")
    yp = tao.lat_list("*", "orbit.vec.4")
    
    # Bending angle and bending radius
    ang = np.full(num_eles, 0.0)
    rho = np.full(num_eles, np.inf)
    
    pipe = tao.cmd("pipe show lat * -att ang -att rho -att k1")
    for line in pipe:
        entries = line.split()
        if entries[0].isdigit():
            ele_idx = int(entries[0])
            ang[ele_idx] = abs(float(entries[5])) if entries[5] != '---' else 0.0
            rho[ele_idx] = abs(float(entries[6])) if entries[6] != '---' else np.inf
    
    # Cumulative bend angle theta
    theta = np.cumsum(ang)
    
    # Face angle on rbends
    xi = np.zeros(num_eles)
    for i in range(num_eles):
        xi[i] = lens[i] / (2.0 * rho[i]) if rho[i] != 0 else 0
    
    # Resonance strengths
    k_min = int(np.floor(k_min))
    k_max = int(np.floor(k_max))
    
    eps_k = np.full(k_max - k_min + 1, 0j)
    for k in range(k_min, k_max + 1):
        eps = 0j
        for i in range(num_eles):
            if keys[i] == "SBend":
                # Edge Effects
                eps += -(1 + k) / rho[i] * (xi[i] * y[i] * np.exp(1j * k * theta[i]) + xi[i-1] * y[i-1] * np.exp(1j * k * theta[i-1]))
                
                # Y Contribution
                eps += 1j * (1 + G) / rho[i] * (y[i] * np.exp(1j * k * theta[i]) - y[i-1] * np.exp(1j * k * theta[i-1]))
                
                # Y' Contribution
                eps += (1 - G / k) * (yp[i] * np.exp(1j * k * theta[i]) - yp[i-1] * np.exp(1j * k * theta[i-1]))
            elif keys[i] == "Quadrupole" or keys[i] == "Sextupole" or keys[i] == "Kicker":
                # Y' Contribution
                eps += (1 + k) * (yp[i] - yp[i-1]) * np.exp(1j * k * theta[i])
        eps_k[k - k_min] = eps / (2 * np.pi)
    
    #for k in range(k_min, k_max + 1):
    #    print(np.abs(eps_k[k - k_min]))
    
    # Polarization transmission
    pol_k = 2. * np.exp(-np.pi * np.abs(eps_k)**2 / (2. * alpha)) - 1
    pol = np.prod(pol_k)
    
    return pol
'''

# Combined Analysis Function
def analyze(tao, verbose):
    
    x_rms, y_rms, x_max, y_max = analyze_orbit(tao, verbose)
    
    tune_x, tune_y, chrom_x, chrom_y = analyze_optics(tao, verbose)
    
    #pol = analyze_polarization(tao, k_min, k_max, G, alpha, verbose)   --- this value is wrong, so skip it
    
    if verbose:
        print()
        print("Lattice Analysis")
        print(f"  X RMS:\t{x_rms:.7f} mm")
        print(f"  Y RMS:\t{y_rms:.7f} mm")
        print(f"  X MAX:\t{x_max:.7f} mm")
        print(f"  Y MAX:\t{y_max:.7f} mm")
        print(f"  TUNE X:\t{tune_x:.6f}")
        print(f"  TUNE Y:\t{tune_y:.6f}")
        print(f"  CHROM X:\t{chrom_x:.7f}")
        print(f"  CHROM Y:\t{chrom_y:.7f}")
        #print(f"  POLARIZATION\t{pol}")
        print()
    
    return [x_rms, y_rms, x_max, y_max, tune_x, tune_y, chrom_x, chrom_y] # removed pol

# When run from CL
if __name__ == "__main__":
    
    # Default parameters from .json file
    with open("orbit_correction/default_params.json") as file:
        params = json.load(file)
    
    # 'Input' Params
    input_tag = params["output"]["tag"]  # the ~output~ tag of correct_lattice is the ~input~ tag for analyze_lattice
    seed = params["seeds"]["default"]
    
    # Lattice Params
    lat_file_dir = params["output"]["lat_dir"]
    lat_file_base = params["lattice"]["base"]
    lat_file_ext = params["lattice"]["ext"]
    default_lat_file = True
    
    # Flags
    verbose = params["flags"]["verbose"]
    # not including the other flags for now
    
    # Parse CL Arguments
    for idx, argv in enumerate(sys.argv):   # -l, -i, and -s overwrite defaults; all the flags params can be overwritten in either direction
        match argv:
            case '-l':
                lat_file = sys.argv[idx + 1]
                default_lat_file = False
            
            case '-i':
                input_tag = sys.argv[idx + 1]
                
            case '-s':
                seed = int(sys.argv[idx + 1])
            
            case "-quiet":
                verbose = False
                
            case "-verbose":
                verbose = True
    
    if default_lat_file:
        lat_file = f"{lat_file_dir}/{lat_file_base}_{input_tag}_{seed}{lat_file_ext}"
    
    '''    
    #k_min = params["spin_tunes"]["k_min"]
    #k_max = params["spin_tunes"]["k_max"]
    #C = params["lattice"]["length"]
    #r = params["lattice"]["rho"]
    #dB_dt = params["lattice"]["dB_dt"]
    #e = scipy.constants.e if params["particle"] == "electron" else None
    #m_e = scipy.constants.m_e if params["particle"] == "electron" else None
    #G = scipy.constants.physical_constants["electron mag. mom. anomaly"][0] if params["particle"] == "electron" else None
    #c = scipy.constants.c
    #alpha = dB_dt * G * C * r * e / (2. * np.pi * m_e * c * c)
    '''
    
    # Initialize Tao Object
    tao = init_tao(lat_file, seed, verbose)
    
    # Analyze
    lat_analysis = analyze(tao, verbose)

