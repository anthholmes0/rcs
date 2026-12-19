import os
import sys
import csv
import json
import numpy as np
from scipy.special import erfinv
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.colorizer as mcolorizer

#----------------------------------------#
#                                        #
#     PLOT DYNAMIC APERTURE TUNE SCAN    #
#                                        #
#----------------------------------------#

if __name__ == "__main__":

    # Get Defaults from JSON File
    with open("dynamic_aperture/default_params.json") as param_file:
        params = json.load(param_file)

    infile = f"{params['analysis']['dir']}/{params['lattice']['base']}_{params['output']['tag']}_{params['analysis']['tag']}{params['analysis']['ext']}"

    verbose = params['flags']['verbose']

    # CL Inputs
    for idx, argv in enumerate(sys.argv):

        if argv == "-i":
            infile = sys.argv[idx + 1]

    # Verify good input file
    while not os.path.isfile(infile):

        use_alternate = input(f"Infile {infile} not found. Provide alternate? (y/n) ")

        if use_alternate == "y":
            infile = input("Infile: ")
            print()

        elif use_alternate == "n":
            exit()

        else:
            pass

    if verbose:
        print()
        print("Initializing")
        print(f"  Infile:\t{infile}")
        print()

        
    # Read Infile #
    
    da_data = []
    
    with open(infile, 'r') as csv_file:
        file = csv.reader(csv_file)

        # Get Params
        is_data = False
        
        for row in file:

            if row[0] == "_X_TUNES":
                x_tunes = [row[i].strip(' 0') for i in range(1, len(row))]  # Lists of strings

            elif row[0] == "_Y_TUNES":
                y_tunes = [row[i].strip(' 0') for i in range(1, len(row))]

            elif row[0] == "DELTA_PZ":
                delta_pz = [row[i].strip() for i in range(1, len(row))]

            elif row[0] == "N_POINTS":
                n_points = int(row[1])

            elif is_data:
                da_data.append([float(row[i]) for i in range(1, len(row))])

            # Matches to the data header row
            elif len(row) == 1:
                is_data = True

    # Map data (demo)
    #for i in range(len(da_data)):
    #    for j in range(len(da_data[i])):
    #        da_data[i][j] = erfinv(da_data[i][j]-0.00000001)
                
    if verbose:
        print("Infile Params")
        #print(f"  X Tunes:\t{', '.join(x_tunes)}")
        #print(f"  Y Tunes:\t{', '.join(y_tunes)}")
        print(f"  X Tunes:\t{x_tunes[0]} -> {x_tunes[-1]}, {len(x_tunes)}")
        print(f"  Y Tunes:\t{y_tunes[0]} -> {y_tunes[-1]}, {len(y_tunes)}")
        print(f"  Deltas:\t{', '.join(delta_pz)}")
        print(f"  Points:\t{n_points}")
        print()
                
    # Plot Data #

    # Remove integer part of tunes / flip y tunes for labeling
    x_tunes = [f"0.{x_tune.split('.')[1]}" for x_tune in x_tunes]
    y_tunes = [f"0.{y_tune.split('.')[1]}" for y_tune in y_tunes]
    y_tunes.reverse()

    # Find extents
    x_tune_min = np.min([float(x_tune) for x_tune in x_tunes])
    y_tune_min = np.min([float(y_tune) for y_tune in y_tunes])

    x_tune_max = np.max([float(x_tune) for x_tune in x_tunes])
    y_tune_max = np.max([float(y_tune) for y_tune in y_tunes])

    tune_dx = float(x_tunes[1]) - float(x_tunes[0])
    tune_dy = float(y_tunes[0]) - float(y_tunes[1]) #bc y tunes have been reversed

    extents = [x_tune_min - tune_dx/2, x_tune_max + tune_dx/2, y_tune_min - tune_dy/2, y_tune_max + tune_dy/2]

    # Define colorizer for color mapping and colorbar
    cmap = plt.get_cmap('plasma').copy()
    cmap.set_bad(color='none')
    norm = mcolors.Normalize(vmin=np.nanmin(da_data), vmax=np.nanmax(da_data))
    #norm = mcolors.Normalize(vmin=0.999999, vmax=np.nanmax(da_data))
    colorizer = mcolorizer.Colorizer(cmap=cmap, norm=norm)

    # Create figure and axes
    fig = plt.figure(figsize=(16, 6, "in"), layout="constrained")
    fig.suptitle(r"Dynamic Aperture vs $Q_x$, $Q_y$")
    
    #axs = fig.subplots(1, len(da_data), sharey=True)
    axs = fig.subplots(1, len(da_data), sharey=False)

    for idx, data in enumerate(da_data):

        data = np.reshape(data, (len(y_tunes), len(x_tunes)))
        data = np.flipud(data.transpose())

        axs[idx].imshow(data, colorizer=colorizer, origin='upper', extent=extents)

        #axs[idx].set_xticks([i for i in range(len(x_tunes))], labels=x_tunes, rotation=-45, rotation_mode='xtick')
        #axs[idx].set_yticks([i for i in range(len(y_tunes))], labels=y_tunes)

        axs[idx].set_title(fr"$\delta$ = {float(delta_pz[idx]):.1%}")
        axs[idx].set_xlabel(r"Fractional $Q_x$")
        #axs[idx].set_ylabel(r"Fractional $Q_y$")

    axs[0].set_ylabel(r"Fractional $Q_y$")

    image = axs[-1].get_images()[0]
    fig.colorbar(image, ax=axs, location='left', fraction=0.1, label=r"Dynamic Aperture Area [mm$^2$]", pad=0.01)
        
    plt.show()
