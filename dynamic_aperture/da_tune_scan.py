import os
import csv
import json
import sys
import psutil
import numpy as np
from pytao import SubprocessTao

#------------------------------------#
#                                    #
#     DYNAMIC APERTURE TUNE SCAN     #
#                                    #
#------------------------------------#


# When run
if __name__ == "__main__":

    # [DEBUG] #
    process = psutil.Process(os.getpid())
    
    # Load Default Parameters
    with open("dynamic_aperture/default_params.json") as infile:
        params = json.load(infile)
        
    init_file_ = params["tao"]["init"]
    lat_file_ = f"{params['lattice']['dir']}/{params['lattice']['base']}{params['lattice']['ext']}"
    plot_file_ = params["tao"]["plot"]
    
    outfile = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}{params['output']['ext']}"
    
    tune_x_min = params["tunes"]["x"]["min"]
    tune_x_max = params["tunes"]["x"]["max"]
    tune_x_num = params["tunes"]["x"]["num"]
    tune_y_min = params["tunes"]["y"]["min"]
    tune_y_max = params["tunes"]["y"]["max"]
    tune_y_num = params["tunes"]["y"]["num"]
    
    chrom_x = params["chroms"]["x"]
    chrom_y = params["chroms"]["y"]

    delta_tune_x_threshold = (tune_x_max - tune_x_min) / tune_x_num / 2
    delta_tune_y_threshold = (tune_y_max - tune_y_min) / tune_y_num / 2
    delta_chrom_threshold = 0.5  # Skips the DA calc if the optimized tunes/chroms differ from the desired values by more than the threshold

    delta_pz = params["da"]["delta_pz"]
    delta_pz_str = ', '.join([str(pz) for pz in delta_pz])
    
    n_points = params["da"]["n_points"]
    
    # Flags
    verbose = params["flags"]["verbose"]
    noplot_ = not params["flags"]["plot"]
    pause = params["flags"]["pause"]
    write = params["flags"]["write"]
    
    # CL Arguments ???
    
    # Main #
    
    if verbose:
        print()
        print("#------------------------------------#")
        print("#                                    #")
        print("#     DYNAMIC APERTURE TUNE SCAN     #")
        print("#                                    #")
        print("#------------------------------------#")
        print()

    if verbose:
        print("Initializing Program")
        print(f"  Init File:\t{init_file_}")
        print(f"  Lat. File:\t{lat_file_}")
        print(f"  Plot File:\t{plot_file_ if not noplot_ else '---'}")
        print(f"  Tune X:\t{tune_x_min} -> {tune_x_max}, {tune_x_num}")
        print(f"  Tune Y:\t{tune_y_min} -> {tune_y_max}, {tune_y_num}")
        print(f"  Deltas:\t{delta_pz_str}")
        print(f"  Points:\t{n_points}")
        print()

    # Create lists of desired tunes
    num_decimals = 6 # Hardcoded
    tune_x_list = [round(tune_x_min + (tune_x_max - tune_x_min) / tune_x_num * (i + 0.5), num_decimals) for i in range(tune_x_num)]
    tune_y_list = [round(tune_y_min + (tune_y_max - tune_y_min) / tune_y_num * (i + 0.5), num_decimals) for i in range(tune_y_num)]
    
    # Create Outfile
    if write:

        # Check if file already exists
        if os.path.isfile(outfile):
            
            # Option to complete a partially finished file
            complete = False
            
            overwrite = input(f"Outfile {outfile} already exists. Overwrite/Complete/New? (o/c/n) ")
            print()

            if overwrite == "o":
                pass
            
            elif overwrite == "c":
                complete = True
                
                # Determine progress from (already extant) outfile
                with open(outfile, 'r') as csv_file:
                    file = csv.reader(csv_file)
                    
                    # HOW TO DETERMINE WHICH TUNES/ETC TO USE:
                    
                    # TWO OPTIONS
                    
                    # EITHER THE (ALREADY EXTANT) OUTFILE
                    
                    # DEFAULT_PARAMS
                
            
            elif overwrite == "n":
                tag = input("Provide new output tag: ")
                outfile = f"{params['output']['dir']}/{params['lattice']['base']}_{tag}{params['output']['ext']}"
                print()
                
            else:
                print("Unknown option '{overwrite}'. Exiting")
                exit()

        if not complete:
            with open(outfile, 'w', newline='') as csv_file:
                csv_writer = csv.writer(csv_file)
                csv_writer.writerow(["_X_TUNES"] + [f" {tune_x:.{num_decimals}f}" for tune_x in tune_x_list])
                csv_writer.writerow(["_Y_TUNES"] + [f" {tune_y:.{num_decimals}f}" for tune_y in tune_y_list])
                csv_writer.writerow(["DELTA_PZ"] + [f" {pz:.3f}" for pz in delta_pz])
                csv_writer.writerow(["N_POINTS"] + [f" {n_points}"])
                csv_writer.writerow(["X/Y.(Qx_i).(Qy_j).(DELTA_m).(N_n)"])
            
    if verbose and write:
        print(f"Outfile:\t{outfile}")
        print()

    if verbose:
        print("--------------------------")
        print()

        
    # Program Loop #
    
    for tune_x_idx, tune_x in enumerate(tune_x_list):
        for tune_y_idx, tune_y in enumerate(tune_y_list):

            if verbose:
                print(f"Starting Calc\t{tune_x_idx * tune_y_num + tune_y_idx+1}/{tune_x_num * tune_y_num}")
                print()
                print("Initializing Tao")
                print(f"  Tune X:\t{tune_x:.{num_decimals}f} ({tune_x_idx+1}/{tune_x_num})")
                print(f"  Tune Y:\t{tune_y:.{num_decimals}f} ({tune_y_idx+1}/{tune_y_num})")
                print()

            # Create Tao Object
            tao = SubprocessTao(
                init_file = init_file_,
                lattice_file = lat_file_,
                plot_file = plot_file_,
                noplot = noplot_,
            )

            # Set DA Params
            tao.cmd(f"set dynamic_aperture pz = {delta_pz_str}")
            tao.cmd(f"set dynamic_aperture n_angle = {n_points}")
            tao.cmd(f"set dynamic_aperture max_angle = {np.pi}")

            # Set Desired Tunes/Chroms
            tao.cmd(f"set dat tunes[1]|meas = {2.0 * np.pi * tune_x}")
            tao.cmd(f"set dat tunes[2]|meas = {2.0 * np.pi * tune_y}")
            tao.cmd(f"set dat chrom[1]|meas = {chrom_x}")
            tao.cmd(f"set dat chrom[2]|meas = {chrom_y}")

            # Optimize Tunes/Chroms Simultaneously
            try:
                if verbose:
                    print("Optimizing")
                
                tao.cmd("run")

                # Check Optimized Params
                tune_x_meas = tao.lat_list('END', 'ele.a.phi')[0] / (2.0 * np.pi)
                tune_y_meas = tao.lat_list('END', 'ele.b.phi')[0] / (2.0 * np.pi)

                delta_tune_x = tune_x - tune_x_meas
                delta_tune_y = tune_y - tune_y_meas
                
                _, chrom_x_str, chrom_y_str = tao.cmd('pipe data_parameter chrom model_value')[0].split(';')
                chrom_x_meas = float(chrom_x_str)
                chrom_y_meas = float(chrom_y_str)

                delta_chrom_x = chrom_x - chrom_x_meas
                delta_chrom_y = chrom_y - chrom_y_meas

                if verbose:
                    print(f"  Tune X:\t{tune_x_meas:.{num_decimals}f} ({delta_tune_x:.{num_decimals}f})")
                    print(f"  Tune Y:\t{tune_y_meas:.{num_decimals}f} ({delta_tune_y:.{num_decimals}f})")
                    print(f"  Chrom X:\t{chrom_x_meas:.{num_decimals}f}")
                    print(f"  Chrom Y:\t{chrom_y_meas:.{num_decimals}f}")
                    print()

                assert abs(delta_tune_x) < delta_tune_x_threshold, "Delta Tune X > Threshold. Skipping DA Calc."
                assert abs(delta_tune_y) < delta_tune_y_threshold, "Delta Tune Y > Threshold. Skipping DA Calc."
                assert abs(delta_chrom_x) < delta_chrom_threshold, "Delta Chrom X > Threshold. Skipping DA Calc"
                assert abs(delta_chrom_y) < delta_chrom_threshold, "Delta Chrom Y > Threshold. Skipping DA Calc"

            except Exception as ex:

                if verbose:
                    print("FAILURE")
                    #print(ex)
                    print()

                # Append 'FAILURE' to Outfile
                if write:
                    with open(outfile, 'a', newline='') as csv_file:
                        csv_writer = csv.writer(csv_file)
                        for pz_idx in range(len(delta_pz)):
                            csv_writer.writerow([f"X/Y.{tune_x_idx+1}.{tune_y_idx+1}.{pz_idx+1}.*", "FAILURE"])

                # Close Tao to Free Memory
                tao.close_subprocess()

                if verbose:
                    mem_mb = process.memory_info().rss / (1024 ** 2)
                    print(f"Post Loop RAM:\t{mem_mb:.2f} MB")
                    print()

                if pause:
                    _ = input("Paused, Any key to continue")
                    print()
                
                if verbose:
                    print("----------------------------")
                    print()
                            
                # Skip Remainder of Loop
                continue
            
                    
            # Calculate Dynamic Aperture
            if verbose:
                print("Calculating DA")

            tao.cmd("set universe 1 dynamic_aperture_calc on")

            # Get DA Data
            da_data = [[]]
            da_data_raw = tao.cmd("pipe da_aperture")

            for row in da_data_raw:

                # Unpack raw data row
                items = row.split(';')
                pz_idx = int(items[0]) # 1-indexed
                n_idx = int(items[1])  # 1-indexed
                x_val = f"{1000.0*float(items[2]):>{num_decimals+3}.{num_decimals}f}"  # In mm
                y_val = f"{1000.0*float(items[3]):>{num_decimals+3}.{num_decimals}f}"  # These are strings its fine

                # Append new row for each pz_idx
                if pz_idx > len(da_data):
                    da_data.append([])
                
                # Prepend x, y data to data row
                da_data[pz_idx-1]= [x_val, y_val] + da_data[pz_idx-1]

                if verbose:
                    print(f"  {delta_pz[pz_idx-1]:.2%}  {n_idx}/{n_points}  {x_val}  {y_val}")
                    
            # Append to Output File
            if write:      
                with open(outfile, 'a', newline='') as csv_file:
                    csv_writer = csv.writer(csv_file)
                    for pz_idx, data_row in enumerate(da_data):
                        csv_writer.writerow([f"X/Y.{tune_x_idx+1}.{tune_y_idx+1}.{pz_idx+1}.*"] + data_row)
                        
                if verbose:
                    print()
                    print(f"Appended to Outfile")

            # Close Tao to Free Memory
            tao.close_subprocess()

            if verbose:
                print()
                mem_mb = process.memory_info().rss / (1024 ** 2)
                print(f"Post Loop RAM:\t{mem_mb:.2f} MB")
                print()

            if pause:
                _ = input("Paused, Any key to continue")
                print()
            
            if verbose:
                print("----------------------------")
                print()

    # Exit
    print("DA Tune Scan Complete")
    print()
    if write:
        print(f"Wrote File:\t{outfile}")
        print()
    print("Exiting")
    print()
