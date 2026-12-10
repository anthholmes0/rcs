import sys
import csv
from pytao import Tao

if __name__ == "__main__":
    
    lat_file = None
    
    # Read CL argument
    for idx, argv in enumerate(sys.argv):
        if argv == "-l":
            lat_file = sys.argv[idx + 1]
            
    # Initialize Tao object
    tao = Tao(
        lattice_file = lat_file,
        noplot = True
    )
    
    # Get desired information
    pipe = tao.cmd("pipe show lat * -floor")
    
    # Create .layout_table file
    lat_file_no_dir = lat_file.split('/')[-1]
    lat_file_base = lat_file_no_dir.split('.')[0]
    outfile = f"{lat_file_base}.layout_table"
    
    with open(outfile, 'w', newline='') as file:
        csv_writer = csv.writer(file)
        csv_writer.writerow(["# ele_name", "ix_ele", "x", "y", "z", "theta", "phi", "psi", "key", "L", "custom1"])
    
    with open(outfile, 'a', newline='') as file:
        csv_writer = csv.writer(file)
        
        for line in pipe:
            entries = line.split()
            if entries[0].isdigit():
                ix_ele = entries[0]
                ele_name = entries[1]
                key = entries[2] if entries[2] != "SBend" else "Sbend"
                L = entries[4]
                x = entries[5]
                y = entries[6]
                z = entries[7]
                theta = entries[8]
                phi = entries[9]
                psi = entries[10]
                custom1 = 0.0
                
                csv_writer.writerow([ele_name, ix_ele, x, y, z, theta, phi, psi, key, L, custom1])
                
    print(f"Wrote Outfile: {outfile}")