import csv
import json
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

if __name__ == "__main__":
    
    # CSV Files to Plot
    with open("orbit_correction/default_params.json") as infile:
        params = json.load(infile)
        
    csv_files_dir = params["output"]["data_dir"]
    csv_files_ext = params["output"]["data_ext"]
    
    cmap = plt.colormaps["plasma"]
    
    plot_which = [
        {
            "file": 'HV_HV_All',
            "label": 'All BPMs\nAll Corrs.',
            "color": cmap(0.00),
            "offset": (0.03, 0.00),
            "marker": "o",
            "markersize": 6
        },
        {
            "file": 'HV_HV_Single',
            "label": 'All BPMs\nSingle-Plane Corrs.',
            "color": cmap(0.15),
            "offset": (-0.09, -0.015),
            "marker": "v",
            "markersize": 6
        },
        {
            "file": 'HV_HV_Dual',
            "label": 'All BPMs\nDual-Plane Corrs.',
            "color": cmap(0.30),
            "offset": (0.025, -0.015),
            "marker": "s",
            "markersize": 6
        },
        {
            "file": 'OO_HV_All',
            "label": 'Dual-Plane BPMs\nAll Corrs.',
            "color": cmap(0.50),
            "offset": (0.025, 0.0065),
            "marker": "*",
            "markersize": 8
        },
        {
            "file": 'OO_HV_Single',
            "label": 'Dual-Plane BPMs\nSingle-Plane Corrs.',
            "color": cmap(0.65),
            "offset": (0.01, -0.02),
            "marker": "P",
            "markersize": 6
        },
        {
            "file": 'OO_HV_Dual',
            "label": 'Dual-Plane BPMs\nDual-Plane Corrs.',
            "color": cmap(0.80),
            "offset": (-0.08, -0.02),
            "marker": "X",
            "markersize": 6
        }
    ]
    
    # Initialize Plots
    fig = plt.figure(layout='constrained', figsize=(8,6))
    
    ax = fig.subplots()
    ax.set_title("Corrected Orbit X/Y RMS")
    ax.set_xlabel("X RMS [mm]")
    ax.set_ylabel("Y RMS [mm]")
    ax.set_xlim((0.0, 0.7))
    ax.set_ylim((0.07, 0.15))
    
    # Read data into variables and plot
    for plot in plot_which:
        
        x_rms_data = []
        y_rms_data = []
        
        x_rms_mean = None
        y_rms_mean = None
        
        x_rms_std = None
        y_rms_std = None
        
        csv_file = csv_files_dir + '/' + plot["file"] + csv_files_ext
        
        with open(csv_file, 'r') as file:
            data = csv.reader(file)
            
            for row in data:
                if row[0].replace(" ", "").isdigit():
                    x_rms_data.append(float(row[1]))
                    y_rms_data.append(float(row[2]))
                
                elif row[0] == "MEAN":
                    x_rms_mean = float(row[1])
                    y_rms_mean = float(row[2])
                    
                elif row[0] == "STD":
                    x_rms_std = float(row[1])
                    y_rms_std = float(row[2])
        
        # Plotting
        ax.errorbar(
            x_rms_mean,
            y_rms_mean,
            y_rms_std,
            x_rms_std,
            #marker = 'o',
            color = plot["color"],
            linewidth = 0.0,
            elinewidth = 1.0,
            capsize = 4.0
        )
        
        ellipse = mpatches.Ellipse((x_rms_mean, y_rms_mean), 2*x_rms_std, 2*y_rms_std)
        ellipse.set(color = plot["color"], alpha = 0.2, linewidth = 0.0)
        ax.add_artist(ellipse)
        
        ax.plot(
            x_rms_data,
            y_rms_data,
            color = plot["color"],
            alpha = 0.4,
            marker = plot["marker"],
            markersize = plot["markersize"],
            markeredgewidth = 0.0,
            linewidth = 0.0
        )
        
        ax.annotate(
            plot["label"],
            xy = (x_rms_mean, y_rms_mean),
            xytext = (x_rms_mean + plot["offset"][0], y_rms_mean + plot["offset"][1]),
            arrowprops = dict(arrowstyle = '-')
        )
        
        
    #ax.legend()
    
    plt.show()