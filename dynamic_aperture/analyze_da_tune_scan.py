import os
import sys
import csv
import json
import numpy as np
import scipy.integrate
import matplotlib.pyplot as plt

#--------------------------------------------#
#                                            #
#     ANALYZE DYNAMIC APERTURE TUNE SCAN     #
#                                            #
#--------------------------------------------#

'''




MAJOR UPGRADES UNDERWAY

THIS WON'T RUN IN ITS CURRENT STATE





'''


# Function to take in the DA points for a given delta_pz and return a 'merit' value
def calc_da_merit(da_points, emit_x, emit_y, method):
    
    if method == "Area":

        area = 0
        for i in range(len(da_points)-1):
            area += (da_points[i+1, 0] - da_points[i, 0]) * (da_points[i+1, 1] + da_points[i, 1]) / 2
    
        return area

    elif method == "Width":

        width = da_points[-1][0] - da_points[0][0]

        return width

    elif method == "Height":

        height = max([da_point[1] for da_point in da_points])

        return height

    # NOT FUNCTIONAL AT THE MOMENT, HAVE BEEN REMOVED FROM ALLOWED ANAL METHODS #
    elif method == "Sigmas" or method == "Percent":

        # Integration bounds (hardcoded for now)
        int_x_min, int_x_max = -10, 10
        int_y_min, int_y_max = 0, 10

        # Prepend/Postpend Integration Bounds
        da_points = [[int_x_min, int_y_min]] + da_points + [[int_x_max, int_y_min]]

        # Compute the complementary integral (the region outside the DA bounds)
        c_integral = 0
        for i in range(len(da_points)-1):
            x1, y1 = da_points[i]
            x2, y2 = da_points[i+1]

            m = (y2 - y1) / (x2 - x1)
            b = -m * x1 + y1
            
            result = scipy.integrate.dblquad(
                lambda y, x: np.exp(-(x**2 / emit_x**2 + y**2 / emit_y**2)/2),
                x1, x2,
                lambda x: m*x + b,
                lambda x: int_y_max,
            )

            c_integral += result[0]

        # Normalize
        c_percent = c_integral / (np.pi * emit_x * emit_y) #INCORRECT - NEEDS FIXING BEFORE USAGE

        # Convert to standard percent
        percent = 1.0 - c_percent

        if method == "Percent":
            return percent

        else: # method == "emitmas"
            return np.sqrt(-2 * np.log(c_percent))
            
    else:
        return 0

# CL Arguments
#   -p <param_file>
#   -i <input_file>

if __name__ == "__main__":
    
    #----------INIT----------#
    
    param_file = "dynamic_aperture/default_params.json"
    
    # CL option to pass a non-default param file
    for idx, argv in enumerate(sys.argv):
        
        if argv == "-p":
            param_file = sys.argv[idx + 1]

    # Load Params
    with open(param_file) as file:
        params = json.load(file)

    # Input Files
    da_file = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}{params['output']['ext']}"
    gamma_file = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}_{params['output']['gamma_file']}{params['output']['ext']}"
    
    # Output File
    anal_file = f"{params['analysis']['dir']}/{params['lattice']['base']}_{params['output']['tag']}_{params['analysis']['tag']}{params['analysis']['ext']}"

    # Analysis Method
    allowed_anal_methods = ['Area', 'Width', 'Height', 'Beam']
    anal_method = params['analysis']['method']
    
    # Emittances
    emit_x = params["beam"]["emit_x"] # In nm
    emit_y = params["beam"]["emit_y"]

    # Flags
    verbose = params["flags"]["verbose"]
    # write = params["flags"]["write"]
    
    # I know its more or less useless to check the da file exists
    # bc if it doesn't the program will exit anyway just a little more angrily
    
    # Verify Good DA File
    if not os.path.isfile(da_file):
        print()
        print(f"DA File '{da_file}' not found")
        print()
        print("Go fix your param file")
        print()
        print("Exiting")
        exit(1)

    # Verify Good Anal Method (i mean you don't want to use a bad one)
    if anal_method not in allowed_anal_methods:
        print()
        print(f"Analysis method '{anal_method}' not recognized.")
        print()
        print("Go fix your param file")
        print()
        print("Exiting")
        print()
        exit(1)

    if verbose:
        print()
        print("#--------------------------------------------#")
        print("#                                            #")
        print("#     ANALYZE DYNAMIC APERTURE TUNE SCAN     #")
        print("#                                            #")
        print("#--------------------------------------------#")
        print()
        print("Initializing Program")
        print(f"  Param File:\t{param_file}")
        print(f"  DA File:\t{da_file}")
        print(f"  Anal. File:\t{anal_file}")
        print(f"  Method:\t{anal_method}")
        print()

    # Create Anal File?

    #----------MAIN----------#
    
    # Theres the question of whether the tunes should come from the param file or the DA file
    # Like they should be the same, but it's possible that they're different
    # The only thing that really needs the tunes is writing the header of the output file
    

    # Read DA File
    with open(da_file, 'r') as f:
        file = csv.reader(f)

        # Get Params
        for row in file:

            if row[0] == "_X_TUNES":
                x_tunes = [row[i].strip(' 0') for i in range(1, len(row))]  # Lists of strings

            elif row[0] == "_Y_TUNES":
                y_tunes = [row[i].strip(' 0') for i in range(1, len(row))]

            elif row[0] == "DELTA_PZ":
                delta_pz = [row[i].strip() for i in range(1, len(row))]

            elif row[0] == "N_POINTS":
                n_points = int(row[1])

        if verbose:
            print("Infile Parameters")
            print(f"  X Tunes:\t{', '.join(x_tunes)}")
            print(f"  Y Tunes:\t{', '.join(y_tunes)}")
            #print(f"  X Tunes:\t{x_tunes[0]} -> {x_tunes[-1]}, {len(x_tunes)}")
            #print(f"  Y Tunes:\t{y_tunes[0]} -> {y_tunes[-1]}, {len(y_tunes)}")
            print(f"  Deltas:\t{', '.join(delta_pz)}")
            print(f"  Points:\t{n_points}")
            print()

        # Go back to beginning of file
        csv_file.seek(0)
            
        # Get Data and Calculate Merit

        if verbose:
            print("Calculating Merits")
        
        is_data = False
        da_merits = []
        num_data_rows = 0
        
        for row in file:

            if is_data:

                num_data_rows += 1
                
                index_str = row[0].split('.')

                if row[1] != "FAILURE":
                    da_data = np.reshape([float(row[i]) for i in range(1, len(row))], (-1, 2))
                    da_merit = calc_da_merit(da_data, emit_x, emit_y, anal_method)

                    da_merits.append(da_merit)

                    if verbose:
                        print(f"  DA.{index_str[1]}.{index_str[2]}.{index_str[3]}\t{da_merit}")

                else:
                    da_merits.append(np.nan)

                    if verbose:
                        print(f"  DA.{index_str[1]}.{index_str[2]}.{index_str[3]}\t{np.nan}")
                        
                
            # Matches to the data header row
            elif len(row) == 1:
                is_data = True

    # Check for incomplete files
    if num_data_rows < len(x_tunes) * len(y_tunes) * len(delta_pz):
        
        if verbose:
            print()
            print("Incomplete File Detected")
            print()
            print("Filling With:\tnp.nan")

        while num_data_rows < len(x_tunes) * len(y_tunes) * len(delta_pz):
            da_merits.append(np.nan)
            num_data_rows += 1
                
    
    # Save DA Data to Outfile
    
    # Reshape da_merits array
    da_merits = np.reshape(da_merits, (-1, len(delta_pz))).transpose()

    with open(outfile, 'w', newline='') as csv_file:
        csv_writer = csv.writer(csv_file)

        # Header
        csv_writer.writerow(["_X_TUNES"] + [f" {float(tune_x):.6f}" for tune_x in x_tunes])
        csv_writer.writerow(["_Y_TUNES"] + [f" {float(tune_y):.6f}" for tune_y in y_tunes])
        csv_writer.writerow(["DELTA_PZ"] + [f" {float(pz):.3f}" for pz in delta_pz])
        csv_writer.writerow(["N_POINTS"] + [f" {n_points}"])
        csv_writer.writerow(["DA.(Qx_i).(Qy_j).(DELTA_m)"]) # EXTEND THIS ? #

        # Data
        for row_idx, data in enumerate(da_merits):
            csv_writer.writerow([f"DA.*.*.{row_idx+1}"] + [f" {datum}" for datum in data])

    if verbose:
        print()
        print(f"Wrote to:\t{outfile}")
        print()
        print("DA Analysis Complete")
        print()
    
    

    
