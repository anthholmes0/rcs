import os
import csv
import json
import sys
#import psutil
import numpy as np
from pytao import SubprocessTao

#------------------------------------#
#                                    #
#     DYNAMIC APERTURE TUNE SCAN     #
#                                    #
#------------------------------------#


# When run
if __name__ == "__main__":

    # CL Inputs
    # Used by sdcc_da_tune_scan_orchestrator.py
    # 
    # -p <param_file>
    # --sdcc <x_tune_idx_offset>
    
    param_file = "dynamic_aperture/default_params.json"
    sdcc_mode = False
    tune_x_idx_offset = 0

    for idx, argv in enumerate(sys.argv):
        
        if argv == "-p":
            param_file = sys.argv[idx + 1]
            
        if argv == "--sdcc":
            sdcc_mode = True
            tune_x_idx_offset = int(sys.argv[idx + 1])
    
    # Load Parameters
    with open(param_file) as infile:
        params = json.load(infile)
    
    # Tao
    init_file = params["tao"]["init"]
    lat_file = f"{params['lattice']['dir']}/{params['lattice']['base']}{params['lattice']['ext']}"
    plot_file = params["tao"]["plot"]

    # Output
    outfile = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}{params['output']['ext']}"

    # Tunes
    tune_x_min = params["tunes"]["x"]["min"]
    tune_x_max = params["tunes"]["x"]["max"]
    tune_x_num = params["tunes"]["x"]["num"]
    tune_y_min = params["tunes"]["y"]["min"]
    tune_y_max = params["tunes"]["y"]["max"]
    tune_y_num = params["tunes"]["y"]["num"]
    
    # Skips the DA calc if the optimized tunes/chroms differ from the desired values by more than the threshold
    delta_tune_x_threshold = (tune_x_max - tune_x_min) / tune_x_num / 2 if tune_x_num != 1 else 0.001
    delta_tune_y_threshold = (tune_y_max - tune_y_min) / tune_y_num / 2 if tune_y_num != 1 else 0.001
    delta_chrom_threshold = 0.5 # Hardcoded
    
    # Chroms
    chrom_x = params["chroms"]["x"]
    chrom_y = params["chroms"]["y"]

    # DA Params
    delta_pz = params["da"]["delta_pz"]
    delta_pz_str = ', '.join([str(pz) for pz in delta_pz])    
    n_points = params["da"]["n_points"]
    
    # Flags
    verbose = params["flags"]["verbose"]
    noplot = not params["flags"]["plot"]
    pause = params["flags"]["pause"]
    write = params["flags"]["write"]

    # Suppresses input requests and sets other flags appropriately (if verbose, standard output goes to the .out file listed in the .sub file)
    if sdcc_mode:
        noplot = True
        pause = False
        write = True
    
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
        print(f"  Param File:\t{param_file}")
        print(f"  Init File:\t{init_file}")
        print(f"  Lat. File:\t{lat_file}")
        print(f"  Plot File:\t{plot_file if not noplot else '---'}")
        print(f"  Tune X:\t{tune_x_min} -> {tune_x_max}, {tune_x_num}")
        print(f"  Tune Y:\t{tune_y_min} -> {tune_y_max}, {tune_y_num}")
        print(f"  Deltas:\t{delta_pz_str}")
        print(f"  Points:\t{n_points}")
        print()

    # Create lists of desired tunes
    num_decimals = 6 # Hardcoded
    tune_x_list = [round(tune_x_min + (tune_x_max - tune_x_min) / tune_x_num * (i + 0.5), num_decimals) for i in range(tune_x_num)]
    tune_y_list = [round(tune_y_min + (tune_y_max - tune_y_min) / tune_y_num * (i + 0.5), num_decimals) for i in range(tune_y_num)]
    
    # Option to complete a partially finished file
    do_completion = False
    last_scan_idx = 0
    
    # Create Outfile
    if write:

        # Check if file already exists (skipped for SDCC mode, existing files will always be overwritten)
        if os.path.isfile(outfile) and not sdcc_mode:
            
            overwrite = input(f"Outfile {outfile} already exists. Overwrite/Complete/Exit? (o/c/e) ")
            print()

            if overwrite == "o":
                pass
            
            elif overwrite == "c":
                do_completion = True
                
                # Double check the default lattice is correct                
                correct_lat = input(f"Correct Lattice? {lat_file} (y/n) ")
                print()
                
                if correct_lat != "y":
                    print("Correct param file lattice before continuing. Exiting")
                    print()
                    exit()
                    
                # Double check the user wants the tunes / delta_pz / n_points present in the outfile
                with open(outfile, 'r') as csv_file:
                    file = csv.reader(csv_file)
                    
                    outfile_x_tunes = []
                    outfile_y_tunes = []
                    outfile_delta_pz = []
                    outfile_n_points = 0
                    outfile_last_row = ''
                    
                    for row in file:
                        
                        if row[0] == "_X_TUNES":
                            outfile_x_tunes = [float(el) for el in row[1:]]
                        
                        elif row[0] == "_Y_TUNES":
                            outfile_y_tunes = [float(el) for el in row[1:]]
                            
                        elif row[0] == "DELTA_PZ":
                            outfile_delta_pz = [float(el) for el in row[1:]]
                            
                        elif row[0] == "N_POINTS":
                            outfile_n_points = int(row[1])
                            
                        else:
                            outfile_last_row = row[0] # Dumb way to get the last row

                # Parse last row to determine which tunes to start at
                last_x_idx, last_y_idx = [int(idx) - 1 for idx in outfile_last_row.split('.')[1:3]]
                last_scan_idx = last_x_idx * len(outfile_y_tunes) + last_y_idx + 1
                num_scans = len(outfile_x_tunes) * len(outfile_y_tunes)

                # Check the user wants to use the outfile params
                print("Outfile Params")
                print(f"  X TUNES:\t{outfile_x_tunes}")
                print(f"  Y TUNES:\t{outfile_y_tunes}")
                print(f"  DELTA PZ:\t{outfile_delta_pz}")
                print(f"  N POINTS:\t{outfile_n_points}")
                print(f"  LAST SCAN:\t{last_scan_idx}/{num_scans} ({last_x_idx + 1}/{len(outfile_x_tunes)}) ({last_y_idx + 1}/{len(outfile_y_tunes)})")
                print()
                
                correct_params = input("Use Outfile Params? (y/n) ")
                print()
                
                if correct_params != "y":
                    print("Could not complete scan as desired. Exiting")
                    print()
                    exit()
                
                # Set scan parameters from outfile
                tune_x_list = outfile_x_tunes
                tune_y_list = outfile_y_tunes
                delta_pz = outfile_delta_pz
                n_points = outfile_n_points

            else:
                print("Exiting")
                print()
                exit()

        # Create a new outfile if not do_completion (always done in SDCC mode)
        if not do_completion:
            
            with open(outfile, 'w', newline='') as csv_file:
                
                # Write header (no header in SDCC mode)
                if not sdcc_mode:
                    csv_writer = csv.writer(csv_file)
                    csv_writer.writerow(["_X_TUNES"] + [f" {tune_x:.{num_decimals}f}" for tune_x in tune_x_list])
                    csv_writer.writerow(["_Y_TUNES"] + [f" {tune_y:.{num_decimals}f}" for tune_y in tune_y_list])
                    csv_writer.writerow(["DELTA_PZ"] + [f" {pz:.3f}" for pz in delta_pz])
                    csv_writer.writerow(["N_POINTS"] + [f" {n_points}"])
                    csv_writer.writerow(["X/Y.(Qx_i).(Qy_j).(DELTA_m).(N_n)"])
                else:
                    pass
        
        # Append a trailing new line character if do_completion
        else:
            with open(outfile, 'rb+') as file:
                file.seek(-1, os.SEEK_END)
                if file.read(1) != b'\n':
                    file.write(b'\n')
            
    if verbose and write:
        print(f"Outfile:\t{outfile}")
        print()

    if verbose:
        print("#------------------------------------#")
        print()

        
    # Tune Scan Loop #
    
    for tune_x_idx, tune_x in enumerate(tune_x_list):
        for tune_y_idx, tune_y in enumerate(tune_y_list):

            scan_idx = tune_x_idx * tune_y_num + tune_y_idx + 1 # 1 indexed

            # Skip completed scans if do_completion
            if do_completion and scan_idx <= last_scan_idx:
                continue

            if verbose:
                print(f"Starting Calc\t{scan_idx}/{tune_x_num * tune_y_num}")
                print()
                print("Initializing Tao")
                #print(f"  Tune X:\t{tune_x:.{num_decimals}f} ({tune_x_idx+1}/{tune_x_num})")
                #print(f"  Tune Y:\t{tune_y:.{num_decimals}f} ({tune_y_idx+1}/{tune_y_num})")
                print()

            # Create Tao Object
            tao = SubprocessTao(
                init_file = init_file,
                lattice_file = lat_file,
                plot_file = plot_file,
                noplot = noplot,
            )

            # Set DA Params
            tao.cmd(f"set dynamic_aperture pz = {delta_pz_str}")
            tao.cmd(f"set dynamic_aperture n_angle = {n_points}")
            tao.cmd(f"set dynamic_aperture max_angle = {np.pi}")

            # Set Target Chroms
            #tao.cmd(f"set dat tunes[1]|meas = {2.0 * np.pi * tune_x}")
            #tao.cmd(f"set dat tunes[2]|meas = {2.0 * np.pi * tune_y}")
            tao.cmd(f"set dat chrom[1]|meas = {chrom_x}")
            tao.cmd(f"set dat chrom[2]|meas = {chrom_y}")

            # Adjust Tunes/Chroms
            try:
                if verbose:
                    print("Setting Tunes/Chroms")

                # Use set tune command to quickly adjust tunes
                tao.cmd(f"set tune {tune_x} {tune_y}") 

                # Use lm optimizer to correct chroms
                tao.cmd("run")

                # Check Optimized Params
                tune_x_meas = tao.lat_list('END', 'ele.a.phi')[0] / (2.0 * np.pi)
                tune_y_meas = tao.lat_list('END', 'ele.b.phi')[0] / (2.0 * np.pi)

                delta_tune_x = tune_x_meas - tune_x
                delta_tune_y = tune_y_meas - tune_y
                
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
                    print()
                    print(ex)
                    print()

                # Append 'FAILURE' to Outfile
                if write:
                    with open(outfile, 'a', newline='') as csv_file:
                        csv_writer = csv.writer(csv_file)
                        for pz_idx in range(len(delta_pz)):
                            csv_writer.writerow([f"X/Y.{tune_x_idx+tune_x_idx_offset+1}.{tune_y_idx+1}.{pz_idx+1}.*", "FAILURE"])

                # Close Tao to Free Memory
                tao.close_subprocess()

                #if verbose:
                #    mem_mb = process.memory_info().rss / (1024 ** 2)
                #    print(f"Post Loop RAM:\t{mem_mb:.2f} MB")
                #    print()

                if pause:
                    _ = input("Paused, Any key to continue")
                    print()
                
                if verbose:
                    print("#------------------------------------#")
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
                
                # Prepend x, y data to data row (so that the x vals are increasing left to right)
                da_data[pz_idx-1]= [x_val, y_val] + da_data[pz_idx-1]

                if verbose:
                    print(f"  {delta_pz[pz_idx-1]:.2%}  {n_idx}/{n_points}  {x_val}  {y_val}")
                    
            # Append to Output File
            # tune_x_idx_offset is used in SDCC mode when the DA scan gets split over multiple jobs
            if write:      
                with open(outfile, 'a', newline='') as csv_file:
                    csv_writer = csv.writer(csv_file)
                    for pz_idx, data_row in enumerate(da_data):
                        csv_writer.writerow([f"X/Y.{tune_x_idx+tune_x_idx_offset+1}.{tune_y_idx+1}.{pz_idx+1}.*"] + data_row)
                        
                if verbose:
                    print()
                    print(f"Appended to Outfile")
                    print()

            # Close Tao to Free Memory
            tao.close_subprocess()

            #if verbose:
            #    print()
            #    mem_mb = process.memory_info().rss / (1024 ** 2)
            #    print(f"Post Loop RAM:\t{mem_mb:.2f} MB")
            #    print()

            if pause:
                _ = input("Paused, Any key to continue")
                print()
            
            if verbose:
                print("#------------------------------------#")
                print()

    # Exit
    print("DA Tune Scan Complete")
    print()
    if write:
        print(f"Wrote File:\t{outfile}")
        print()
    print("Exiting")
    print()
