import os
import csv
import json
import sys
import numpy as np
from pytao import SubprocessTao

#------------------------------------#
#                                    #
#     DYNAMIC APERTURE TUNE SCAN     #
#                                    #
#------------------------------------#

'''
Executed from ~/rcs directory

CL Arguments:
    -p <param_file>
    --sdcc <tune_x_idx_offset> (only used by sdcc_da_tune_scan_orchestrator.py)

'''

if __name__ == "__main__":

    #----------INIT----------#

    param_file = "dynamic_aperture/default_params.json"
    sdcc_mode = False
    tune_x_idx_offset = 0

    # CL option for alternate param_file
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
    da_file = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}{params['output']['ext']}"
    gamma_file = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}_{params['output']['gamma_file']}{params['output']['ext']}"

    # Tunes
    tune_x_min = params["tunes"]["x"]["min"]
    tune_x_max = params["tunes"]["x"]["max"]
    tune_x_num = params["tunes"]["x"]["num"]
    tune_y_min = params["tunes"]["y"]["min"]
    tune_y_max = params["tunes"]["y"]["max"]
    tune_y_num = params["tunes"]["y"]["num"]

    # Create lists of desired tunes
    num_decimals = 6 # Hardcoded
    tune_x_list = [round(tune_x_min + (tune_x_max - tune_x_min) / tune_x_num * (i + 0.5), num_decimals) for i in range(tune_x_num)]
    tune_y_list = [round(tune_y_min + (tune_y_max - tune_y_min) / tune_y_num * (i + 0.5), num_decimals) for i in range(tune_y_num)]
    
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
    dpz_num = len(delta_pz)
    n_points = params["da"]["n_points"]
    
    # Flags
    verbose = params["flags"]["verbose"]
    noplot = not params["flags"]["plot"]
    pause = params["flags"]["pause"]
    write = params["flags"]["write"]

    # Suppresses input requests and sets other flags appropriately (if verbose, standard output goes to the .out file listed in the Submit object)
    if sdcc_mode:
        noplot = True
        pause = False

    # Double check the user wants writing disabled
    if not write and not sdcc_mode:

        print()
        do_write = input("File writing is disabled. Turn on? (y/n) ")

        if do_write == "y":
            write = True

    # Create DA File and Gamma File
    if write:

        # If the DA file already exists, double check the user meant to overwrite the file
        if os.path.isfile(da_file) and not sdcc_mode:

            print()
            do_overwrite = input(f"DA File '{da_file}' already exists. Overwrite? (y/n) ")

            if do_overwrite != "y":
                print()
                print("Go fix your param file bud")
                print()
                print("Exiting")
                print()
                exit(0)

        # Create DA File
        with open(da_file, 'w', newline='') as csv_file:

            # Write header (no header in SDCC mode)
            if not sdcc_mode:
                csv_writer = csv.writer(csv_file)
                csv_writer.writerow(["_X_TUNES"] + [f" {tune_x:.{num_decimals}f}" for tune_x in tune_x_list])
                csv_writer.writerow(["_Y_TUNES"] + [f" {tune_y:.{num_decimals}f}" for tune_y in tune_y_list])
                csv_writer.writerow(["DELTA_PZ"] + [f" {pz:.3f}" for pz in delta_pz])
                csv_writer.writerow(["N_POINTS"] + [f" {n_points}"])
                csv_writer.writerow(["X/Y.(Qx_i).(Qy_j).(DELTA_m).(N_n)"])

        # No check for existence
        # The gamma file will only exist if the DA file exists, and if the DA file is being overwritten, then the gamma file might as well be overwritten too (its free)

        with open(gamma_file, 'w', newline='') as csv_file:

            # Write header (no header in SDCC mode)
            if not sdcc_mode:
                csv_writer = csv.writer(csv_file)
                csv_writer.writerow(["_X_TUNES"] + [f" {tune_x:.{num_decimals}f}" for tune_x in tune_x_list])
                csv_writer.writerow(["_Y_TUNES"] + [f" {tune_y:.{num_decimals}f}" for tune_y in tune_y_list])
                csv_writer.writerow(["DELTA_PZ"] + [f" {pz:.3f}" for pz in delta_pz])
                csv_writer.writerow(["N_POINTS"] + [f" {n_points}"])
                csv_writer.writerow(["X/Y.(Qx_i).(Qy_j)"])

    if verbose:
        print()
        print("#------------------------------------#")
        print("#                                    #")
        print("#     DYNAMIC APERTURE TUNE SCAN     #")
        print("#                                    #")
        print("#------------------------------------#")
        print()
        print("Initializing Program")
        print(f"  Param File:\t{param_file}")
        print("  -")
        print(f"  Init File:\t{init_file}")
        print(f"  Lat. File:\t{lat_file}")
        print(f"  Plot File:\t{plot_file if not noplot else '---'}")
        print("  -")
        print(f"  Out File:\t{da_file if write else '---'}")
        print(f"  Gamma File:\t{gamma_file if write else '---'}")
        print("  -")
        print(f"  Tune X:\t{tune_x_min} -> {tune_x_max}, {tune_x_num}")
        print(f"  Tune Y:\t{tune_y_min} -> {tune_y_max}, {tune_y_num}")
        print(f"  Deltas:\t{delta_pz_str}")
        print(f"  Points:\t{n_points}")
        print()
        print("#------------------------------------#")
        print()

    #----------MAIN----------#

    # Preallocate data arrays initialized with None
    # N Cols = Label + N Data
    da_array = [[None] * (1 + 2 * n_points) for _ in range(tune_x_num * tune_y_num * dpz_num)]
    gamma_array = [[None] * (1 + 2) for _ in range(tune_x_num * tune_y_num)]
    
    for tune_x_idx, tune_x in enumerate(tune_x_list):
        for tune_y_idx, tune_y in enumerate(tune_y_list):

            scan_idx = tune_x_idx * tune_y_num + tune_y_idx

            if verbose:
                print(f"Starting Calc\t{scan_idx + 1}/{tune_x_num * tune_y_num}")
                print()
                print("Initializing Tao")
                print()

            # Create Tao Subprocess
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
            tao.cmd(f"set dat chrom[1]|meas = {chrom_x}")
            tao.cmd(f"set dat chrom[2]|meas = {chrom_y}")

            # Adjust Tunes/Chroms (CAN FAIL)
            try:
                if verbose:
                    print("Setting Tunes/Chroms")

                # Use set tune command to quickly adjust tunes (CAN FAIL)
                tao.cmd(f"set tune {tune_x} {tune_y}") 

                # Use lm optimizer to correct chroms (data/vars loaded in .init file)
                tao.cmd("run")

                # Check Optimized Params
                tune_x_meas = tao.lat_list('END', 'ele.a.phi')[0] / (2.0 * np.pi)
                tune_y_meas = tao.lat_list('END', 'ele.b.phi')[0] / (2.0 * np.pi)

                delta_tune_x = tune_x_meas - tune_x
                delta_tune_y = tune_y_meas - tune_y
                
                _, chrom_x_str, chrom_y_str = tao.cmd('pipe data_parameter chrom model_value')[0].split(';')
                chrom_x_meas = float(chrom_x_str)
                chrom_y_meas = float(chrom_y_str)

                delta_chrom_x = chrom_x_meas - chrom_x
                delta_chrom_y = chrom_y_meas - chrom_y

                if verbose:
                    print(f"  Tune X:\t{tune_x_meas:.{num_decimals}f} ({delta_tune_x:.{num_decimals}f})")
                    print(f"  Tune Y:\t{tune_y_meas:.{num_decimals}f} ({delta_tune_y:.{num_decimals}f})")
                    print(f"  Chrom X:\t{chrom_x_meas:.{num_decimals}f}")
                    print(f"  Chrom Y:\t{chrom_y_meas:.{num_decimals}f}")
                    print()

                # This is a holdover from when I was using the lm optimizer to set the tunes AND chroms
                # Using the 'set tune' command *might* mean this step is unnecessary, but I haven't tested it rigorously
                assert abs(delta_tune_x) < delta_tune_x_threshold, "Delta Tune X > Threshold. Skipping DA Calc."
                assert abs(delta_tune_y) < delta_tune_y_threshold, "Delta Tune Y > Threshold. Skipping DA Calc."
                assert abs(delta_chrom_x) < delta_chrom_threshold, "Delta Chrom X > Threshold. Skipping DA Calc"
                assert abs(delta_chrom_y) < delta_chrom_threshold, "Delta Chrom Y > Threshold. Skipping DA Calc"

                # If we get to here, we're good

                # Get gamma_x/y at injection and add to gamma array
                gamma_x = tao.lat_list('BEGINNING', 'ele.a.gamma')[0]
                gamma_y = tao.lat_list('BEGINNING', 'ele.b.gamma')[0]
                gamma_array[scan_idx] = [f"X/Y.{tune_x_idx+tune_x_idx_offset+1}.{tune_y_idx+1}", gamma_x, gamma_y]

                if verbose:
                    print("Injection Gammas")
                    print(f"  Gamma X:\t{gamma_x:.{num_decimals}f}")
                    print(f"  Gamma Y:\t{gamma_y:.{num_decimals}f}")
                    print()

                # Calculate Dynamic Aperture
                if verbose:
                    print("Calculating DA")

                tao.cmd("set universe 1 dynamic_aperture_calc on")

                # Get DA Data
                da_data_raw = tao.cmd("pipe da_aperture")

                # For each delta_pz, concat the n_points' x_val, y_val into one row
                for dpz_idx in range(dpz_num):

                    da_data = []
                    for n_idx in range(n_points):

                        # Parse and format
                        items = da_data_raw[dpz_idx * n_points + n_idx].split(';')
                        x_val = round(1000 * float(items[2]), num_decimals)
                        y_val = round(1000 * float(items[3]), num_decimals)

                        # Prepend x/y vals (so that the x_vals are in ascending order left to right)
                        da_data = [x_val, y_val] + da_data

                        if verbose:
                            print(f"  {delta_pz[dpz_idx]:.2%}  {n_idx + 1}/{n_points}  {x_val:>{num_decimals+3}f}  {y_val:>{num_decimals+3}f}")

                    # Add da_data row to da_array
                    da_array[scan_idx * dpz_num + dpz_idx] = [f"X/Y.{tune_x_idx+tune_x_idx_offset+1}.{tune_y_idx+1}.{dpz_idx+1}.*"] + da_data

            except Exception as ex:

                # Set data rows to np.nan
                for dpz_idx in range(dpz_num):
                    da_array[scan_idx * dpz_num + dpz_idx] = [f"X/Y.{tune_x_idx+tune_x_idx_offset+1}.{tune_y_idx+1}.{dpz_idx+1}.*"] + [np.nan] * (2 * n_points)

                gamma_array[scan_idx] = [f"X/Y.{tune_x_idx+tune_x_idx_offset+1}.{tune_y_idx+1}"] + [np.nan] * 2

                if verbose:
                    print()
                    print("FAILED")
                    print()
                    print(ex)
                    print()

            finally:

                if pause:
                    _ = input("Paused, Any key to continue")

                # Close Tao to Free Memory
                tao.close_subprocess()

                if verbose:
                    print()
                    print("#------------------------------------#")
                    print()

    #----------EXIT----------#

    if verbose:
        print("DA Tune Scan Complete")
        print()

    # Write DA File and Gamma File
    if write and verbose:

        with open(da_file, 'a', newline='') as file:
            csv_writer = csv.writer(file)
            csv_writer.writerows(da_array)

        print(f"Wrote DA File:\t{da_file}")
        print()

        with open(gamma_file, 'a', newline='') as file:
            csv_writer = csv.writer(file)
            csv_writer.writerows(gamma_array)

        print(f"Wrote Gammas:\t{gamma_file}")
        print()

    if verbose:
        print("Exiting")
        print()
