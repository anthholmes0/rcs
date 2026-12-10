import csv
import json
import numpy as np
import matplotlib.pyplot as plt

#plt.rcParams['text.usetex'] = True

if __name__ == "__main__":
    
    # CSV Files to Plot
    with open("orbit_correction/default_params.json") as infile:
        params = json.load(infile)
    
    csv_files_dir = params["output"]["data_dir"]
    csv_files_ext = params["output"]["data_ext"]
    
    csv_files_base = [
        'All_BPMs',
        'HO_OV',
        'OO_HV'
    ]
    
    labels = [
        'HV_HV',
        'HO_OV',
        'OO_HV'
    ]
    
    csv_files = [csv_files_dir + "/" + csv_file_base + csv_files_ext for csv_file_base in csv_files_base]
    num_csv_files = len(csv_files)
    
    # Initialize Plots
    fig = plt.figure(layout='constrained', figsize=(8,6))
    subfigs = fig.subfigures(1, 2, wspace=0.07)
    axW = subfigs[0].subplots(1,1)
    axNE, axSE = subfigs[1].subplots(2, 1)
    
    alpha_ = 0.4
    idx_offset = 0.05
    
    # 'West' Axes - Orbit RMS Data
    axW.set_title('Corrected Orbit X/Y RMS')
    axW.set_xlabel('BPM Configuration')
    axW.set_ylabel('Orbit RMS [mm]')
    axW.set_xlim((-0.5, num_csv_files - 0.5))
    axW.set_ylim((0.0, 0.6))
    #axW.minorticks_on()
    axW.grid(axis='y', which='both')
    axW.set_xticks(
        range(num_csv_files),
        labels = labels,
        rotation = 0.0,
        rotation_mode = 'xtick'
    )
    axW.set_yticks(np.linspace(0.0, 0.6, 7))
    #axW.set_yticks(np.linspace(0.05, 0.55, 6), minor=True)
    
    # 'Northeast' Axes - Tune Data
    axNE.set_title('Corrected X/Y Tunes')
    axNE.set_xlabel('BPM Configuration')
    axNE.set_ylabel(r'Tune - Target Tune    $[10^{-4}]$')
    axNE.set_xlim((-0.5, num_csv_files - 0.5))
    axNE.set_ylim((-3, 3))
    axNE.grid(axis='y')
    axNE.set_xticks(
        range(num_csv_files),
        labels = labels,
        rotation = 0.0,
        rotation_mode = 'xtick'
    )
    axNE.set_yticks(np.linspace(-3, 3, 7))
    
    # 'Southeat' Axes - Chrom Data
    axSE.set_title('Corrected X/Y Chroms')
    axSE.set_xlabel('BPM Configuration')
    axSE.set_ylabel(r'Chrom - Target Chrom    $[10^{-2}]$')
    axSE.set_xlim((-0.5, num_csv_files - 0.5))
    axSE.set_ylim((-1, 1.15))
    axSE.grid(axis='y')
    axSE.set_xticks(
        range(num_csv_files),
        labels = labels,
        rotation = 0.0,
        rotation_mode = 'xtick'
    )
    axSE.set_yticks(np.linspace(-1, 1, 5))
    
    # Read in data and plot
    for idx, csv_file in enumerate(csv_files):
        
        # Horrific i know
        x_rms_data = []
        y_rms_data = []
        tune_x_data = []
        tune_y_data = []
        chrom_x_data = []
        chrom_y_data = []
        depol_data = []
        
        x_rms_target = None
        y_rms_target = None
        tune_x_target = None
        tune_y_target = None
        chrom_x_target = None
        chrom_y_target = None
        depol_target = None
        
        x_rms_mean = None
        y_rms_mean = None
        tune_x_mean = None
        tune_y_mean = None
        chrom_x_mean = None
        chrom_y_mean = None
        depol_mean = None
        
        x_rms_std = None
        y_rms_std = None
        tune_x_std = None
        tune_y_std = None
        chrom_x_std = None
        chrom_y_std = None
        depol_std = None
        
        # Read data into variables
        with open(csv_file, 'r') as file:
            data = csv.reader(file)
            
            for row in data:
                if row[0].isdigit():
                    x_rms_data.append(float(row[1]))
                    y_rms_data.append(float(row[2]))
                    tune_x_data.append(float(row[3]))
                    tune_y_data.append(float(row[4]))
                    chrom_x_data.append(float(row[5]))
                    chrom_y_data.append(float(row[6]))
                    depol_data.append(float(row[7]))
                    
                elif row[0] == "TARGET":
                    x_rms_target = float(row[1])
                    y_rms_target = float(row[2])
                    tune_x_target = float(row[3])
                    tune_y_target = float(row[4])
                    chrom_x_target = float(row[5])
                    chrom_y_target = float(row[6])
                    depol_target = float(row[7])
                    
                elif row[0] == "MEAN":
                    x_rms_mean = float(row[1])
                    y_rms_mean = float(row[2])
                    tune_x_mean = float(row[3])
                    tune_y_mean = float(row[4])
                    chrom_x_mean = float(row[5])
                    chrom_y_mean = float(row[6])
                    depol_mean = float(row[7])
                    
                elif row[0] == "STD":
                    x_rms_std = float(row[1])
                    y_rms_std = float(row[2])
                    tune_x_std = float(row[3])
                    tune_y_std = float(row[4])
                    chrom_x_std = float(row[5])
                    chrom_y_std = float(row[6])
                    depol_std = float(row[7])
        
        num_lattices = len(x_rms_data)
        
        # For tunes and chroms we're interested in the offset from the target
        tune_x_data = 1e4 * (np.array(tune_x_data) - tune_x_target)
        tune_y_data = 1e4 * (np.array(tune_y_data) - tune_y_target)
        chrom_x_data = 1e2 * (np.array(chrom_x_data) - chrom_x_target)
        chrom_y_data = 1e2 * (np.array(chrom_y_data) - chrom_y_target)
        
        #---Plotting---#
        
        x_pos_x = np.full(num_lattices, idx - idx_offset)
        x_pos_y = np.full(num_lattices, idx + idx_offset)
        
        # Orbit RMS
        axW.plot(
            x_pos_x,
            x_rms_data,
            color = 'blue',
            alpha = alpha_,
            marker = 'o',
            markeredgewidth = 0.0,
            linewidth = 0.0
        )
        axW.plot(
            x_pos_y,
            y_rms_data,
            color = 'orange',
            alpha = alpha_,
            marker = 'o',
            markeredgewidth = 0.0,
            linewidth = 0.0
        )
        
        # Tunes
        axNE.plot(
            x_pos_x,
            tune_x_data,
            color = 'blue',
            alpha = alpha_,
            marker = 'o',
            markeredgewidth = 0.0,
            linewidth = 0.0
        )
        axNE.plot(
            x_pos_y,
            tune_y_data,
            color = 'orange',
            alpha = alpha_,
            marker = 'o',
            markeredgewidth = 0.0,
            linewidth = 0.0
        )
        
        # Chroms
        axSE.plot(
            x_pos_x,
            chrom_x_data,
            color = 'blue',
            alpha = alpha_,
            marker = 'o',
            markeredgewidth = 0.0,
            linewidth = 0.0
        )
        axSE.plot(
            x_pos_y,
            chrom_y_data,
            color = 'orange',
            alpha = alpha_,
            marker = 'o',
            markeredgewidth = 0.0,
            linewidth = 0.0
        )
        
    
    # Legends
    axW.legend(['X RMS', 'Y RMS'])
    legend = axW.get_legend()
    legend.legend_handles[0].set_alpha(1.0)
    legend.legend_handles[1].set_alpha(1.0)
    
    axNE.legend([r'$Q_x$', r'$Q_y$'])
    legend = axNE.get_legend()
    legend.legend_handles[0].set_alpha(1.0)
    legend.legend_handles[1].set_alpha(1.0)
    
    axSE.legend([r'$\xi_x$', r'$\xi_y$'])
    legend = axSE.get_legend()
    legend.legend_handles[0].set_alpha(1.0)
    legend.legend_handles[1].set_alpha(1.0)
    
    # Show plot
    plt.show()
    

