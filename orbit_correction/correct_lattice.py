import sys
import json
import numpy as np
from pytao import Tao

# Returns initialized Tao object
def init_tao(lattice_file_, params, seed, verbose, noplot_):
    
    init_file_ = params["tao"]["init"]
    plot_file_ = params["tao"]["plot"]
    
    tune_x_target = params["tunes"]["x"]
    tune_y_target = params["tunes"]["y"]
    
    chrom_x_target = params["chroms"]["x"]
    chrom_y_target = params["chroms"]["y"]
    
    # Initialize the Tao object
    tao = Tao(
        init_file = init_file_,
        lattice_file = lattice_file_,
        plot_file = plot_file_,
        noplot = noplot_,
    )
    
    # Set the random seed
    tao.cmd(f"set global random_seed = {seed}")
    
    # Set the target tunes
    tao.cmd(f"set dat tunes[1]|meas = {2.0 * np.pi * tune_x_target}")
    tao.cmd(f"set dat tunes[2]|meas = {2.0 * np.pi * tune_y_target}")
    
    # Set the target chroms
    tao.cmd(f"set dat chrom[1]|meas = {chrom_x_target}")
    tao.cmd(f"set dat chrom[2]|meas = {chrom_y_target}")
    
    if verbose:
        print()
        print("Initializing Tao")
        print(f"  Init File:\t{init_file_}")
        print(f"  Lattice File:\t{lattice_file_}")
        print(f"  Plot File:\t{plot_file_}")
        print(f"  Random Seed:\t{seed}" + (" --> Bmad will use system clock to set true random seed" if seed == 0 else ""))
        print(f"  Tune X:\t{tune_x_target}")
        print(f"  Tune Y:\t{tune_y_target}")
        print(f"  Chrom X:\t{chrom_x_target}")
        print(f"  Chrom Y:\t{chrom_y_target}")
        print()
    
    # Return the Tao object
    return tao

# Returns Orbit State
def get_bpm_state(tao):
    
    # BPMs      orbit.state = 1 if orbit exists, != 1 if not
    state_arr = tao.lat_list("monitor::*", "orbit.state")
    num_bpms = np.size(state_arr)
    num_good_bpms = np.count_nonzero(state_arr == 1)
    
    return (num_good_bpms == num_bpms), num_good_bpms, num_bpms

# Return Lattice State
def get_lattice_state(tao, verbose=False):
    
    # BPMs
    good_orbit, num_good_bpms, num_bpms = get_bpm_state(tao)

    # X RMS     orbit.vec.1 = orbit x pos if orbit exists, = 0 if not
    orbit_x_data = 1000. * tao.lat_list("monitor::*", "orbit.vec.1")
    orbit_x_rms = np.sqrt(np.mean(orbit_x_data[0:(num_good_bpms-1)] ** 2))

    # Y RMS     orbit.vec.3 = orbit y pos if orbit exists, = 0 if not
    orbit_y_data = 1000. * tao.lat_list("monitor::*", "orbit.vec.3")
    orbit_y_rms = np.sqrt(np.mean(orbit_y_data[0:(num_good_bpms-1)] ** 2))
    
    # TUNES     ele.a.phi/ele.b.phi = phase advance if orbit exists, = 0 if not
    tune_x = tao.lat_list("END", "ele.a.phi")[0] / (2.0 * np.pi)
    tune_y = tao.lat_list("END", "ele.b.phi")[0] / (2.0 * np.pi)

    # CHROM     
    _, chrom_x_str, chrom_y_str = tao.cmd('pipe data_parameter chrom model_value')[0].split(';')
    chrom_x = float(chrom_x_str)
    chrom_y = float(chrom_y_str)
    
    if verbose:
        print(f"  Good BPMs:\t{num_good_bpms}/{num_bpms}")
        print(f"  X RMS:\t{np.round(orbit_x_rms, 6)} mm")
        print(f"  Y RMS:\t{np.round(orbit_y_rms, 6)} mm")
        print(f"  TUNE X:\t{np.round(tune_x, 6) if num_good_bpms == num_bpms else '--'}")
        print(f"  TUNE Y:\t{np.round(tune_y, 6) if num_good_bpms == num_bpms else '--'}")
        print(f"  CHROM X:\t{np.round(chrom_x, 6) if num_good_bpms == num_bpms else '--'}")
        print(f"  CHROM Y:\t{np.round(chrom_y, 6) if num_good_bpms == num_bpms else '--'}")
        print()
    
    # Return data as tuple -- I'm only returning the data I'm using currently
    return good_orbit, orbit_x_rms, orbit_y_rms

# Set which BPMs and Correctors to use
def set_bpm_config(tao, bpm_config):
    
    h_init = bpm_config["h"]["init"]
    h_step = bpm_config["h"]["step"]
    v_init = bpm_config["v"]["init"]
    v_step = bpm_config["v"]["step"]
    
    num_good_bpms = get_bpm_state(tao)[1]
    
    #tao.cmd(f"use dat orbit.x[{h_init}:{num_good_bpms}:{h_step}]")
    #tao.cmd(f"use dat orbit.y[{v_init}:{num_good_bpms}:{v_step}]")
    
    # Hardcoding the fuck out of this
    tao.cmd(f"use dat orbit.x[2:{num_good_bpms}:2,1:{num_good_bpms}:16]")
    tao.cmd(f"use dat orbit.y[2:{num_good_bpms}:2,1:{num_good_bpms}:16]")
    
def set_cor_config(tao, cor_config):
    
    h_init = cor_config["h"]["init"]
    h_step = cor_config["h"]["step"]
    v_init = cor_config["v"]["init"]
    v_step = cor_config["v"]["step"]
    
    num_good_bpms = get_bpm_state(tao)[1]
    
    tao.cmd(f"use var h_kickers[{h_init}:{num_good_bpms}:{h_step}]")
    tao.cmd(f"use var v_kickers[{v_init}:{num_good_bpms}:{v_step}]")
    

# Call Misalignment File and Prepare Lattice for Optimization
def misalign_lattice(tao, verbose=False):
    
    # Get misalignment file from .json
    with open("orbit_correction/default_params.json") as file:
        params = json.load(file)
    
    misalignment_file = params["tao"]["misalignment"]
    
    # Set lattice to open -- this is bc the misaligned lattice may not have a good closed orbit initially
    tao.cmd("set branch 0 geometry = open")
    
    # Call the misalignment command file and rescale plots
    try:
        tao.cmd(f"call {misalignment_file}")
        tao.cmd("scale")
    except Exception as ex:
        pass
    
    if verbose:
        print("Misaligning Lattice")
        print("  Geometry:\tOpen")
        print(f"  Command File:\t{misalignment_file}")
        print()
    
    if verbose:
        print("Initial State")
    
    # Return initial lattice state
    return get_lattice_state(tao, verbose)
    
# Orbit Correction
def correct_orbit(tao, config, verbose=False, header="Correcting Orbit"):
    
    if verbose:
        print(header)
    
    # Set optimizer data
    tao.cmd("veto dat *")
    set_bpm_config(tao, config["bpm"])
    tao.cmd("use dat orbit.match") # kinda cheating ??
    tao.cmd("use dat good_lattice") # sometimes not enough
    tao.cmd("use dat cor*")
        
    # Set optimizer variables
    tao.cmd("veto var *")
    set_cor_config(tao, config["cor"])
    
    # Run optimizer
    try:
        tao.cmd("run")
        tao.cmd("scale")
    except Exception as ex:
        pass
    
    # Return lattice state
    return get_lattice_state(tao, verbose)

# Tune Correction
def correct_tunes(tao, verbose=False, header="Correcting Tunes"):
    
    if verbose:
        print(header)
    
    # Set optimizer data
    tao.cmd("veto dat *")
    tao.cmd("use dat tunes")
    
    # Set optimizer variables
    tao.cmd("veto var *")
    tao.cmd("use var quadrupoles")
    
    # Run optimizer
    try:
        tao.cmd("run")
    except Exception as ex:
        pass
    
    # Return lattice state
    return get_lattice_state(tao, verbose)

# Chrom Correction
def correct_chrom(tao, verbose=False, header="Correcting Chroms"):
    
    if verbose:
        print(header)
        
    # Set optimizer data
    tao.cmd("veto dat *")
    tao.cmd("use dat chrom")
    
    # Set optimizer variables
    tao.cmd("veto var *")
    tao.cmd("use var sextupoles")
    
    # Run optimizer
    tao.cmd("run")
    
    # Return lattice state
    return get_lattice_state(tao, verbose)

# Full Correction
def full_correction(tao, config, verbose=False, header="Full Correction"): # NOTE: not used currently--the full correction was sometimes misbehaving
    
    if verbose:
        print(header)
        
    # Set optimizer data
    tao.cmd("veto dat *")
    set_bpm_config(tao, config["bpm"])
    tao.cmd("use dat orbit.match")
    tao.cmd("use dat tunes")
    tao.cmd("use dat chrom")
    tao.cmd("use dat good_lattice")
    tao.cmd("use dat cor*")
    
    # Set optimizer variables
    tao.cmd("veto var *")
    set_cor_config(tao, config["cor"])
    tao.cmd("use var quadrupoles")
    tao.cmd("use var sextupoles")
    
    # Run optimizer
    tao.cmd("run")
    
    # Return lattice state
    return get_lattice_state(tao, verbose)

# Main Correction Function
def correct(tao, config, verbose=False):
    
    # Misalign the Lattice
    good_orbit, orbit_x_rms, orbit_y_rms = misalign_lattice(tao, verbose)
    
    # Set RF off -- this helps avoid some optimizer issues apparently
    tao.cmd("set global rf_on = F")
    
    if verbose:
        print("RF:\t\tOff")
        print()    
    
    # Loop Orbit Corrections
    if verbose:
        print("Beginning Open Orbit Correction")
        print()
    
    num_iter = 0
    max_iter = 10
    delta_rms_for_progress = 0.01
    progress = True
    
    while (not good_orbit or progress) and num_iter < max_iter:
        
        num_iter += 1
        
        # Store pre-opt lattice state
        prev_orbit_x_rms = orbit_x_rms
        prev_orbit_y_rms = orbit_y_rms
        
        # Run orbit correction
        good_orbit, orbit_x_rms, orbit_y_rms = correct_orbit(tao, config, verbose, f"Iter. {num_iter}/{max_iter}")
        
        # Check for progress
        progress = (prev_orbit_x_rms - orbit_x_rms > delta_rms_for_progress) or (prev_orbit_y_rms - orbit_y_rms > delta_rms_for_progress)
        
        # If no progress, run one more orbit correction and check for progress again (sometimes it helps)
        if not progress and num_iter < max_iter:
            
            num_iter += 1
            
            prev_orbit_x_rms = orbit_x_rms
            prev_orbit_y_rms = orbit_y_rms
            
            good_orbit, orbit_x_rms, orbit_y_rms = correct_orbit(tao, config, verbose, f"Iter {num_iter}/{max_iter}")
            
            progress = (prev_orbit_x_rms - orbit_x_rms > delta_rms_for_progress) or (prev_orbit_y_rms - orbit_y_rms > delta_rms_for_progress)
        
        if verbose and good_orbit and not progress:
            print("No Additional Progress")
            print()
        
        # Exit if the optimizer can't make the orbit good after max iterations
        if num_iter == max_iter and not good_orbit:
            print(f"Could not correct orbit after {max_iter} iterations. Exiting")
            exit()
    
    if verbose:
        print("Open Orbit Correction Complete")
        print()
    
    # Set the geometry to closed
    tao.cmd("set branch 0 geometry = closed")
    
    if verbose:
        print("Beginning Closed Lattice Correction")
        print("  Geometry:\tClosed")
        print()
    
    # Correct Orbit
    good_orbit, orbit_x_rms, orbit_y_rms = correct_orbit(tao, config, verbose, "Orbit Correction #1")
    
    # Correct Tunes
    correct_tunes(tao, verbose, "Tune Correction #1")
    
    # Correct Chroms
    correct_chrom(tao, verbose, "Chrom Correction #1")
    
    # Correct Tunes Again
    correct_tunes(tao, verbose, "Tune Correction #2")
    
    # Correct Orbit Again
    correct_orbit(tao, config, verbose, "Orbit Correction #2")
    
    # Set RF On
    tao.cmd("set global rf_on = T")
    
    if verbose:
        print("RF:\t\tOn")
        print()

# Write Corrected Bmad Lattice
def write_lattice(tao, output_lat_file, verbose=False):
    tao.cmd(f"write bmad {output_lat_file}")
    
    if verbose:
        print(f"Wrote Lattice File: {output_lat_file}")
        print()

# If run from CL
if __name__ == "__main__":
    
    # Load default parameters from .json file
    with open("orbit_correction/default_params.json") as file:
        params = json.load(file)
    
    # Lattice Params
    lat_file_dir = params["lattice"]["dir"]
    lat_file_base = params["lattice"]["base"]
    lat_file_ext = params["lattice"]["ext"]
    lat_file = f"{lat_file_dir}/{lat_file_base}{lat_file_ext}"
    
    # Output Params
    output_lat_dir = params["output"]["lat_dir"]
    output_tag = params["output"]["tag"] if params["output"]["tag"] != "" else params["config"]["tag"]
    
    # Seed Param
    seed = params["seeds"]["default"]
    
    # Flag Params
    verbose = params["flags"]["verbose"]
    noplot = not params["flags"]["plot"]    # Tao takes a 'noplot' parameter
    pause = params["flags"]["pause"]        # Pauses on completion, in case one wishes to inspect the orbit before exiting
    write = params["flags"]["write"]
    
    # Parse CL Arguments
    for idx, argv in enumerate(sys.argv):   # -l, -o, and -s overwrite defaults; all the flags params can be overwritten in either direction
        match argv:
            case '-l':
                lat_file = sys.argv[idx + 1]
            
            case '-o':
                output_tag = sys.argv[idx + 1]
                
            case '-s':
                seed = int(sys.argv[idx + 1])
            
            case "-quiet":
                verbose = False
                
            case "-verbose":
                verbose = True
                
            case "-noplot":
                noplot = True
                
            case "-plot":
                noplot = False
            
            case "-nopause":
                pause = False
            
            case "-pause":
                pause = True
                
            case "-nowrite":
                write = False
                
            case "-write":
                write = True
            
    # Intialize Tao Object
    tao = init_tao(lat_file, params, seed, verbose, noplot)
    
    # Run Correction Algorithm
    correct(tao, params["config"], verbose)
    
    # Write Lattice File
    if write:
        lat_file_no_dir = lat_file.split('/')[-1]       # Designed to handle a non-default lattice from the -l flag
        lat_file_base = lat_file_no_dir.split('.')[0]
        output_lat_file = f"{output_lat_dir}/{lat_file_base}_{output_tag}_{seed}{lat_file_ext}"
        
        write_lattice(tao, output_lat_file, verbose)
    
    # Pause for pics?
    if pause:
        input("Paused. Antyhing to Exit.")

    # Exit Tao
    tao.cmd("exit")