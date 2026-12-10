import numpy as np
from matplotlib import pyplot as plt

# Number of DAs to plot
num_das = 11

# Number of DA energies
num_energies = 3

# Number of points per plot
num_points = 11

filename = "output.txt"

# Store all info in large arrays
x_arr = np.zeros((num_das,num_energies,num_points))
y_arr = np.zeros((num_das,num_energies,num_points))

# Define limits for acceptance
# Hardcoded
num_points_ellipse = 1000

# RCSV5S1_start_qfsh0
#beta_x = 14.58155093
#beta_y = 0.86832891

# 45-cell RCS
#beta_x = 45.15741603
#beta_y = 0.85640024

# 48-cell RCS
#beta_x = 44.36868439
#beta_y = 0.98469556

# 50-cell RCS
#beta_x = 62.43041932
#beta_y = 1.03339302

# 40-cell RCS, non-zero dispersion, v2
#beta_x = 28.38995807
#beta_y = 1.46008835

# 40-cell RCS, non-zero dispersion, v3
#beta_x = 27.53323084
#beta_y = 1.46698175

# 40-cell RCS, matched geometry, v2
#beta_x = 26.29116520
#beta_y = 1.75986318

# 50-cell RCS matched geometry with extra matching quads
#alpha =/= 0 at injection, so use 1/gamma instead of beta
#beta_x = 1./0.03742571
#beta_y = 1./0.96964169

# Vahid's new 60-cell RCS; "Study"
#beta_x = 9.11281935
#beta_y = 3.74360464

# Vahid's new 40-cell RCS; "Study_40Cells"
#beta_x = 16.17624567
#beta_y = 1.72153443

# 40-cell RCS, matched geometry, v5
#beta_x = 20.45071871
#beta_y = 3.17847560

# 50-cell RCS matched geometry with extra matching quads and same length extraction drift
#alpha =/= 0 at injection, so use 1/gamma instead of beta
#beta_x = 1./0.03496571
#beta_y = 1./0.62089603

# 40-cell RCS, vahid's 20260420 update
#beta_x = 23.77510911
#beta_y = 2.01836441

# 40-cell RCS, vahid's 20260423b update
#beta_x = 25.28787234
#beta_y = 2.31526831

# 40-cell RCS, Eliana's version
#alpha =/= 0 at injection, so use 1/gamma instead of beta
#beta_x = 1./0.31389550
#beta_y = 1./0.59701820

# 40-cell RCS, vahid's zero-dispersion lattice
#beta_x = 22.23429435
#beta_y = 3.29182110

# 40-cell RCS, Eliana's version v2
#alpha =/= 0 at injection, so use 1/gamma instead of beta
#beta_x = 1./0.31370135
#beta_y = 1./0.60191143

# 40-cell RCS, Eliana's version v2, reduced quad families v2; unchanged with r0 specified
#alpha =/= 0 at injection, so use 1/gamma instead of beta
#beta_x = 1./0.33156379
#beta_y = 1./0.59737844

# RCS9GeV40CellV1.bmad
#alpha =/= 0 at injection, so use 1/gamma instead of beta
beta_x = 1./0.39951738
beta_y = 1./0.35402687

x_max6 = np.sqrt(36.*170.e-9*beta_x)*1.e3
y_max6 = np.sqrt(36.*65.e-9*beta_y)*1.e3

x_max4 = np.sqrt(16.*170.e-9*beta_x)*1.e3
y_max4 = np.sqrt(16.*65.e-9*beta_y)*1.e3

# RCSV4S0.bmad
#x_max6 = np.sqrt(36.*170.e-9*25.99999078)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*6.70218602)*1.e3

# RCSV4S0_v2.bmad
#x_max6 = np.sqrt(36.*170.e-9*24.93711349)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*6.85210479)*1.e3

# RCSV4S0_opt4.bmad
#x_max6 = np.sqrt(36.*170.e-9*14.18928831)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*0.87054798)*1.e3

# new_tune_lattices/RCSV4S0_opt4_35_56.bmad
#x_max6 = np.sqrt(36.*170.e-9*28.33216945)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*1.31543852)*1.e3

# new_tune_lattices/RCSV4S0_opt4_18_28.bmad
#x_max6 = np.sqrt(36.*170.e-9*16.34088572)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*0.88027201)*1.e3

# new_tune_lattices/RCSV4S0_opt4_13_21.bmad
#x_max6 = np.sqrt(36.*170.e-9*14.58155093)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*0.86832891)*1.e3

# new_tune_V5_lattices/RCSV5S0_Qy56p45.bmad
#x_max6 = np.sqrt(36.*170.e-9*11.56813449)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*0.78696528)*1.e3

# RCSV5S0_new_extraction_with_septum_tunes_43p1447_56p4825.bmad
#x_max6 = np.sqrt(36.*170.e-9*14.53764779)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*0.94467267)*1.e3

# RCSV5S0_kirsten_modified_251218_start_qfsh0.bmad
#x_max6 = np.sqrt(36.*170.e-9*14.58155093)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*0.86832891)*1.e3

# RCS_10GeV_start_qfsh0.bmad
#x_max6 = np.sqrt(36.*170.e-9*46.27180058)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*1.07938798)*1.e3

# RCS_10GeV_start_qfsh0_more_sextupoles_60_cells.bmad
#x_max6 = np.sqrt(36.*170.e-9*52.82071186)*1.e3
#y_max6 = np.sqrt(36.*65.e-9*1.82553109)*1.e3


x_lim6 = np.arange(num_points_ellipse)*2.*x_max6/num_points_ellipse - x_max6
y_lim6 = y_max6*np.sqrt(1 - (x_lim6/x_max6)**2.)


# RCSV4S0.bmad
#x_max4 = np.sqrt(16.*170.e-9*25.99999078)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*6.70218602)*1.e3

# RCSV4S0_v2.bmad
#x_max4 = np.sqrt(16.*170.e-9*24.93711349)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*6.85210479)*1.e3

# RCSV4S0_opt4.bmad
#x_max4 = np.sqrt(16.*170.e-9*14.18928831)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*0.87054798)*1.e3

# new_tune_lattices/RCSV4S0_opt4_35_56.bmad
#x_max4 = np.sqrt(16.*170.e-9*28.33216945)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*1.31543852)*1.e3

# new_tune_lattices/RCSV4S0_opt4_18_28.bmad
#x_max4 = np.sqrt(16.*170.e-9*16.34088572)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*0.88027201)*1.e3

# new_tune_lattices/RCSV4S0_opt4_13_21.bmad
#x_max4 = np.sqrt(16.*170.e-9*14.58155093)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*0.86832891)*1.e3

# new_tune_V5_lattices/RCSV5S0_Qy56p45.bmad
#x_max4 = np.sqrt(16.*170.e-9*11.56813449)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*0.78696528)*1.e3

# RCSV5S0_new_extraction_with_septum_tunes_43p1447_56p4825.bmad
#x_max4 = np.sqrt(16.*170.e-9*14.53764779)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*0.94467267)*1.e3

# RCSV5S0_kirsten_modified_251218_start_qfsh0.bmad
#x_max4 = np.sqrt(16.*170.e-9*14.58155093)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*0.86832891)*1.e3

# RCS_10GeV_start_qfsh0.bmad
#x_max4 = np.sqrt(16.*170.e-9*46.27180058)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*1.07938798)*1.e3

# RCS_10GeV_start_qfsh0_more_sextupoles_60_cells.bmad
#x_max4 = np.sqrt(16.*170.e-9*52.82071186)*1.e3
#y_max4 = np.sqrt(16.*65.e-9*1.82553109)*1.e3

x_lim4 = np.arange(num_points_ellipse)*2.*x_max4/num_points_ellipse - x_max4
y_lim4 = y_max4*np.sqrt(1 - (x_lim4/x_max4)**2.)

# indices to keep track of position in the arrays.
point_num = 0
energy_num = 0
da_num = 0

# Read file.
with open(filename) as f:
    lines = f.readlines()

    for i in range(len(lines)):
        print(da_num, energy_num, point_num)

        # Get x and y apertures for each point.
        values = lines[i].split(";")
        x_arr[da_num, energy_num, point_num] = float(values[2])
        y_arr[da_num, energy_num, point_num] = float(values[3])

        # Update indices.
        point_num = point_num + 1
        if(point_num == num_points):
            point_num = 0
            energy_num = energy_num + 1
            if(energy_num == num_energies):
                energy_num = 0
                da_num = da_num + 1

    # Make separate plot for each energy.
    for e in range(num_energies):
        plt.figure(e)
        # And separate curve for each seed on same energy plot.
        for d in range(num_das):
            if(d < 0.5):
                plt.plot(x_arr[d,e,:]*1.e3, y_arr[d,e,:]*1.e3, linewidth=5, label="Ideal DA")
                plt.xlabel("Horizontal Acceptance (mm)")
                plt.ylabel("Vertical Acceptance (mm)")
                plt.xlim([-1.2e3*np.max(np.abs(x_arr[d,e,:])), 1.2e3*np.max(np.abs(x_arr[d,e,:]))])
                plt.ylim([0, 1.1e3*np.max(y_arr[d,e,:])])
                plt.plot(x_lim6, y_lim6, linestyle='dashed', linewidth=5, label="6-sigma Acceptance")
                plt.plot(x_lim4, y_lim4, linestyle='dashed', linewidth=5, label="4-sigma Acceptance")
                plt.legend()
            else:
                plt.plot(x_arr[d,e,:]*1.e3, y_arr[d,e,:]*1.e3)



    plt.show()
