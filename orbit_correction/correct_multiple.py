import sys
import csv
import json
import numpy as np
import correct_lattice

# When run from CL
if __name__ == "__main__":
    
    # Load default params from .json file
    with open("orbit_correction/default_params.json") as infile:
        params = json.load(infile)
    
    # Lattice Params
    lat_file_dir = params["lattice"]["dir"]
    lat_file_base = params["lattice"]["base"]
    lat_file_ext = params["lattice"]["ext"]
    lat_file = f"{lat_file_dir}/{lat_file_base}{lat_file_ext}"
    
    # Output Params
    output_lat_dir = params["output"]["lat_dir"]
    output_tag = params["output"]["tag"] if params["output"]["tag"] != "" else params["config"]["tag"]
    
    # Seed Params
    init_seed = params["seeds"]["init"]
    num_seeds = params["seeds"]["num"]
    
    # Flag Params
    verbose = params["flags"]["verbose"]
    noplot = not params["flags"]["plot"]
    pause = params["flags"]["pause"]
    write = params["flags"]["write"]
    
    # Parse CL Arguments
    for idx, argv in enumerate(sys.argv):   # -l, -o, -s, and -n overwrite defaults; all the flags params can be overwritten in either direction
        match argv:
            case '-l':
                lat_file = sys.argv[idx + 1]
            
            case '-o':
                output_tag = sys.argv[idx + 1]
                
            case '-s':
                init_seed = int(sys.argv[idx + 1])
                
            case '-n':
                num_seeds = int(sys.argv[idx + 1])
            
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
    
    # Correction Loop
    if verbose:
        print()
        print("Starting Lattice Correction Loop")
    
    for seed in range(init_seed, init_seed + num_seeds):
        
        # Initialize Tao Object
        tao = correct_lattice.init_tao(lat_file, params, seed, verbose, noplot)
        
        # Run Correction Algorithm
        correct_lattice.correct(tao, params["config"], verbose)
        
        # Pause for Pics?
        if pause:
            input("Paused. Anything to Continue.")
        
        # Write Corrected Lattice
        if write:
            lat_file_no_dir = lat_file.split('/')[-1]       # Designed to handle non-default -l parameters
            lat_file_base = lat_file_no_dir.split('.')[0]
            output_lat_file = f"{output_lat_dir}/{lat_file_base}_{output_tag}_{seed}{lat_file_ext}"
            
            correct_lattice.write_lattice(tao, output_lat_file, verbose)
        
        # Exit tao
        tao.cmd("exit")
        
        if verbose:
            print("--------------------------------------------------")

    if verbose:
        print("Lattice Correction Loop Complete")
        print()