import csv
import numpy as np
import matplotlib.pyplot as plt

if __name__ == "__main__":
    
    # Data lists
    headers = []
    data = []
    means = []
    stds = []
    
    cmap = plt.colormaps['plasma']
    
    # Which datasets to plot, plus label and color data
    plot_which = [
        {
            "header": "HV_HV_All",
            "label": "All BPMs, All Corrs.",
            "color": cmap(0.00),
            "marker": "o",
            "markersize": 6
        },
        {
            "header": "HV_HV_Single",
            "label": "All BPMs, Single-Plane Corrs.",
            "color": cmap(0.15),
            "marker": "v",
            "markersize": 6
        },
        {
            "header": "HV_HV_Dual",
            "label": "All BPMs, Dual-Plane Corrs.",
            "color": cmap(0.30),
            "marker": "s",
            "markersize": 6
        },
        {
            "header": "OO_HV_All",
            "label": "Dual-Plane BPMs, All Corrs.",
            "color": cmap(0.5),
            "marker": "*",
            "markersize": 8
        },
        {
            "header": "OO_HV_Single",
            "label": "Dual-Plane BPMs, Single-Plane Corrs.",
            "color": cmap(0.65),
            "marker": "P",
            "markersize": 6
        },
        {
            "header": "OO_HV_Dual",
            "label": "Dual-Plane BPMs, Dual-Plane Corrs.",
            "color": cmap(0.80),
            "marker": "X",
            "markersize": 6
        },
        {
            "header": "OO_HV_w16_Sin",
            "label": "OO_HV_w16_Single",
            "color": (1, 0, 0, 1),
            "marker": "o",
            "markersize": 6,
        }
    ]
    
    # Read csv file
    infile = "spin_tracking_results.csv"
    with open(infile, 'r') as csv_file:
        csv_reader = csv.reader(csv_file)
        for row in csv_reader:
            headers.append(row[0])
            data.append([float(el) for el in row[1:]])  # Note: data[0,:] are the seeds
    
    # Convert data to np array
    data = np.array(data)
    
    # Calculate means and stds -- Note: mean[0]/stds[0] is the mean/std of the seeds
    means = np.mean(data, 1)
    stds = np.std(data, 1)
    
    # Little print statement
    for idx, header in enumerate(headers):
        if idx != 0:
            print(f"{header}:\t{means[idx]:05.2f} +/- {stds[idx]:.2f}%")
            
    # Plotting
    fig, (ax1, ax2) = plt.subplots(1, 2, layout='constrained', figsize=(16,6))
    
    # Axes 1 is polarization vs seed
    
    ax1.set_title("40 Cell RCS Polarization vs BPM/Corr. Configuration")
    ax1.set_xlabel("Lattice Seed")
    ax1.set_ylabel("Polarization %")
    
    xmin, xmax = (1001, 1016)   # Hardcoded for now
    ymin, ymax = (85, 100)
    
    ax1.set_xlim(xmin - 0.5, xmax + 0.5)
    ax1.set_ylim(ymin, ymax)
    ax1.set_xticks(np.arange(xmin, xmax+1, 1))
    ax1.set_yticks(np.arange(ymin, ymax+1, 1))
    
    ax1.grid()
    
    for plot in plot_which:
        idx = headers.index(plot["header"])
        r,g,b,a = plot["color"]
        lab = plot["label"]
        mark = plot["marker"]
        marksize = plot["markersize"]
        
        ax1.plot(
            data[0,:],
            data[idx,:],
            #color = (r, g, b, 0.25),
            linewidth = 0,
            marker = mark,
            markersize = marksize,
            markerfacecolor = (r, g, b, a),
            markeredgewidth = 0,
            label = lab
        )
        
        # ax1.hlines(
            # means[idx],
            # xmin - 0.5, xmax + 0.5,
            # colors = (r, g, b, a),
            # linestyles = 'dashed',
            # linewidth = 1.2
        # )
        
        # ax1.fill_between(
            # [xmin - 0.5, xmax + 0.5],
            # [means[idx] + stds[idx], means[idx] + stds[idx]],
            # [means[idx] - stds[idx], means[idx] - stds[idx]],
            # color = (r, g, b, 0.05)
        # )

    ax1.legend()
    
    # Axes 2 is polarization by configuration
    
    ax2.set_title("40 Cell RCS Polarization vs BPM/Corr. Configuration")
    ax2.set_xlabel("BPM/Corr. Configuration")
    ax2.set_ylabel("Polarization %")
    
    xmin, xmax = (0, len(plot_which) - 1)
    ymin, ymax = (85, 100)
    
    ax2.set_xlim(xmin - 0.5, xmax + 0.5)
    ax2.set_ylim(ymin, ymax)
    ax2.set_xticks(np.arange(xmin, xmax+1, 1), labels = headers[1:])
    ax2.set_yticks(np.arange(ymin, ymax+1, 1))
    
    ax2.grid()
    
    for i, plot in enumerate(plot_which):
        idx = headers.index(plot["header"])
        r,g,b,a = plot["color"]
        lab = plot["label"]
        mark = plot["marker"]
        marksize = plot["markersize"]
        
        ax2.plot(
            np.full(16, i),
            data[idx,:],
            linewidth = 0,
            marker = mark,
            markersize = marksize,
            markerfacecolor = (r, g, b, a),
            markeredgewidth = 0,
            label = lab
        )
        
        ax2.errorbar(
            i - 0.166,
            means[i+1],
            yerr = stds[i+1],
            linewidth = 0,
            marker = None,
            ecolor = (r, g, b, a),
            elinewidth = 1.5,
            capsize = 4,
            capthick = 1.5
        )
        
        ax2.hlines(
            means[i+1],
            i - 0.5,
            i + 0.166,
            colors = (r, g, b, a),
            linestyles = '--',
            linewidth = 1
        )
        
    ax2.legend()
    
    plt.show()
    