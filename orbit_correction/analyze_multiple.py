import sys
import csv
import json
import numpy as np
import scipy.constants
import analyze_lattice

if __name__ == "__main__":
    
    # Default params from .json file
    with open("orbit_correction/default_params.json") as file:
        params = json.load(file)
    
    # 'Input' Params
    input_tag = params["output"]["tag"] if params["output"]["tag"] != "" else params["config"]["tag"]
    init_seed = params["seeds"]["init"]
    num_seeds = params["seeds"]["num"]
    
    # Lattice Params
    lat_file_dir = params["output"]["lat_dir"]
    lat_file_base = params["lattice"]["base"]
    lat_file_ext = params["lattice"]["ext"]
    default_lat_file = True
    
    # Output Params
    outfile_dir = params["output"]["data_dir"]
    outfile_base = params["output"]["csv"] if params["output"]["csv"] != "" else params["output"]["tag"] if params["output"]["tag"] != "" else params["config"]["tag"]
    outfile_ext = params["output"]["data_ext"]
    
    # Flag Params
    verbose = params["flags"]["verbose"]
    write = params["flags"]["write"] # same as write lattice?
    
    # Parse CL Arguments
    for idx, argv in enumerate(sys.argv):   # -l, -i, -o, -s, and -n overwrite defaults; all the flags params can be overwritten in either direction
        match argv:
            case '-l':
                lat_file_no_seed = sys.argv[idx + 1]        # this is a weird one
                default_lat_file = False
            
            case '-i':
                input_tag = sys.argv[idx + 1]
                outfile_base = input_tag
                
            case '-o':
                outfile_base = sys.argv[idx + 1]
                
            case '-s':
                init_seed = int(sys.argv[idx + 1])
                
            case '-n':
                num_seeds = int(sys.argv[idx + 1])
            
            case "-quiet":
                verbose = False
                
            case "-verbose":
                verbose = True
                
            case "-nowrite":
                write = False
                
            case "-write":
                write = True
                
    if default_lat_file:
        lat_file_no_seed = f"{lat_file_dir}/{lat_file_base}_{input_tag}"
        
    
    # Array for holding lattice data
    lat_data = np.full((num_seeds, 8), np.nan)
        
    # Analyze Lattices
    if verbose:
        print()
        print("Starting Analysis Loop")
        print()
        
    for seed in range(init_seed, init_seed + num_seeds):
        
        lat_file = f"{lat_file_no_seed}_{seed}{lat_file_ext}"
        
        # Initialize Tao Object
        tao = analyze_lattice.init_tao(lat_file, seed, verbose)
        
        # Analyze Lattice
        analysis = analyze_lattice.analyze(tao, verbose)
        
        # Add to lattice data array
        lat_data[seed - init_seed] = analysis
        
        # Exit tao
        tao.cmd("exit")
        
        if verbose:
            print("-------------------------------------------------------------")
        
    # Calculate means and std
    means = np.mean(lat_data, 0)
    stds = np.std(lat_data, 0)
    
    if verbose:
        print("Mean Lattice State")
        print(f"  X RMS:\t{means[0]:.7f} +/- {stds[0]:.7f} mm")
        print(f"  Y RMS:\t{means[1]:.7f} +/- {stds[1]:.7f} mm")
        print(f"  X MAX:\t{means[2]:.7f} +/- {stds[2]:.7f} mm")
        print(f"  Y MAX:\t{means[3]:.7f} +/- {stds[3]:.7f} mm")
        print(f"  TUNE X:\t{means[4]:.6f} +/- {stds[4]:.7f}")
        print(f"  TUNE Y:\t{means[5]:.6f} +/- {stds[5]:.7f}")
        print(f"  CHROM X:\t{means[6]:.7f} +/- {stds[6]:.7f}")
        print(f"  CHROM Y:\t{means[7]:.7f} +/- {stds[7]:.7f}")
        #print(f"  DEPOL:\t{means[6]} \t+/- {stds[6]}")
        print()
    
    # Create outfile csv
    if write:
        outfile = f"{outfile_dir}/{outfile_base}{outfile_ext}"
        
        tune_x_target = params["tunes"]["x"]
        tune_y_target = params["tunes"]["y"]
        chrom_x_target = params["chroms"]["x"]
        chrom_y_target = params["chroms"]["y"]
        
        with open(outfile, 'w', newline='') as csv_file:
            csv_writer = csv.writer(csv_file)
            csv_writer.writerow([
                'SEED',
                '       X_RMS',
                '     Y_RMS',
                '     X_MAX',
                '     Y_MAX',
                '    TUNE_X',
                '    TUNE_Y',
                '   CHROM_X',
                '   CHROM_Y'
            ]) # removed depol
        
        with open(outfile, 'a', newline='') as csv_file:
            
            csv_writer = csv.writer(csv_file)
            
            for seed in range(init_seed, init_seed + num_seeds):
                #csv_writer.writerow([seed] + lat_data[seed - init_seed].tolist())
                csv_writer.writerow([
                    f"  {seed}",
                    f" {lat_data[seed - init_seed][0]:.7f}",
                    f" {lat_data[seed - init_seed][1]:.7f}",
                    f" {lat_data[seed - init_seed][2]:.7f}",
                    f" {lat_data[seed - init_seed][3]:.7f}",
                    f" {lat_data[seed - init_seed][4]:.6f}",
                    f" {lat_data[seed - init_seed][5]:.6f}",
                    f" {lat_data[seed - init_seed][6]:.7f}",
                    f" {lat_data[seed - init_seed][7]:.7f}"
                ])
                
            csv_writer.writerow([
                "TARGET",
                f" {0:.7f}",
                f" {0:.7f}",
                f" {0:.7f}",
                f" {0:.7f}",
                f" {tune_x_target:.6f}",
                f" {tune_y_target:.6f}",
                f" {chrom_x_target:.7f}",
                f" {chrom_y_target:.7f}"
            ]) # removed depol

            csv_writer.writerow([
                "MEAN",
                f"   {means[0]:.7f}",
                f" {means[1]:.7f}",
                f" {means[2]:.7f}",
                f" {means[3]:.7f}",
                f" {means[4]:.6f}",
                f" {means[5]:.6f}",
                f" {means[6]:.7f}",
                f" {means[7]:.7f}"
            ])
            
            csv_writer.writerow([
                "STD",
                f"    {stds[0]:.7f}",
                f" {stds[1]:.7f}",
                f" {stds[2]:.7f}",
                f" {stds[3]:.7f}",
                f" {stds[4]:.7f}",
                f" {stds[5]:.7f}",
                f" {stds[6]:.7f}",
                f" {stds[7]:.7f}"
            ])
            
        if verbose:
            print(f'Wrote Outfile:\t{outfile}')
            print()
            print("Analysis Complete")
            print()