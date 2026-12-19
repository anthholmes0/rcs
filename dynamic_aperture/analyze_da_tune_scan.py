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
    
# Main #
if __name__ == "__main__":

    # Load default params
    with open("dynamic_aperture/default_params.json") as param_file:
        params = json.load(param_file)

    infile = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}{params['output']['ext']}"
    outfile = f"{params['analysis']['dir']}/{params['lattice']['base']}_{params['output']['tag']}_{params['analysis']['tag']}{params['analysis']['ext']}"

    allowed_anal_methods = ['Area', 'Width', 'Height']
    anal_method = params['analysis']['method']
    
    emit_x = params["beam"]["emit_x"] # In nm
    emit_y = params["beam"]["emit_y"]

    verbose = params["flags"]["verbose"]

    # CL Inputs
    manual_outfile = False
    for idx, argv in enumerate(sys.argv):

        if argv == "-i":
            infile = sys.argv[idx + 1]
            outfile = f"{params['analysis']['dir']}/{infile.split('/')[-1].split('.')[0]}_{params['analysis']['tag']}{params['analysis']['ext']}"

        if argv == "-o":
            outfile = sys.argv[idx + 1]
            manual_outfile = True

    # Start #
    if verbose:
        print()
        print("#--------------------------------------------#")
        print("#                                            #")
        print("#     ANALYZE DYNAMIC APERTURE TUNE SCAN     #")
        print("#                                            #")
        print("#--------------------------------------------#")
        print()
    

    # Verify good input file
    while not os.path.isfile(infile):

        use_alternate = input(f"Infile {infile} not found. Provide alternate? (y/n) ")

        if use_alternate == "y":
            infile = input("Infile: ")
            print()

            if not manual_outfile:
                outfile = f"{infile.split('.')[0]}_{params['analysis']['tag']}{params['output']['ext']}"

        elif use_alternate == "n":
            exit()

        else:
            pass

    # Verify good anal method
    if anal_method not in allowed_anal_methods:
        print(f"Analysis method {anal_method} not recognized. Using 'Area'.")
        print()
        anal_method = "Area"

    if verbose:
        print("Initializing")
        print(f"  Infile:\t{infile}")
        print(f"  Outfile:\t{outfile}")
        print(f"  Method:\t{anal_method}")
        print()

    # Read CSV
    with open(infile, 'r') as csv_file:
        file = csv.reader(csv_file)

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
    
    

    
