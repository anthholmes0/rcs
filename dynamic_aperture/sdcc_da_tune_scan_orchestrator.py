import subprocess
import json
import htcondor2 as htcondor
import classad2 as classad
import time
import sys
import os
import csv
from collections import Counter
<<<<<<< HEAD
=======
import math
>>>>>>> 4b66b58 (sdcc mode updates)

#-----------------------#
#     DA TUNE SCAN      #
#   SDCC ORCHESTRATOR   #
#-----------------------#

'''

Execute from rcs directory

'''

if __name__ == "__main__":
    
    #----------Initialization----------#
    
    param_file = "dynamic_aperture/default_params.json"
    
    # CL option for alternate param file
    for idx, argv in enumerate(sys.argv):
        
        if argv == "-p":
            param_file = sys.argv[idx + 1]
    
    # Load Parameters
    with open(param_file) as infile:
        params = json.load(infile)

    # Files
    init_file = params["tao"]["init"]
    lat_file = params["lattice"]["dir"] + "/" + params["lattice"]["base"] + params["lattice"]["ext"]
    
    # Output
    outfile = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}{params['output']['ext']}"
  
    # X Tunes
    tune_x_min = params["tunes"]["x"]["min"]
    tune_x_max = params["tunes"]["x"]["max"]
    tune_x_num = params["tunes"]["x"]["num"]
    tune_y_min = params["tunes"]["y"]["min"]
    tune_y_max = params["tunes"]["y"]["max"]
    tune_y_num = params["tunes"]["y"]["num"]
    
    num_decimals = 6 # Hardcoded
    tune_x_list = [round(tune_x_min + (tune_x_max - tune_x_min) / tune_x_num * (i + 0.5), num_decimals) for i in range(tune_x_num)]
    tune_y_list = [round(tune_y_min + (tune_y_max - tune_y_min) / tune_y_num * (i + 0.5), num_decimals) for i in range(tune_y_num)]
    
    # Chroms
    chrom_x = params["chroms"]["x"]
    chrom_y = params["chroms"]["y"]
    
    # DA Params
    delta_pz = params["da"]["delta_pz"]
    delta_pz_str = ', '.join([str(pz) for pz in delta_pz])    
    n_points = params["da"]["n_points"]
    
    # Flags
    verbose = params["flags"]["verbose"]
    write = params["flags"]["write"]
    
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
        print(f"  Out File:\t{outfile if write else '---'}")
        print(f"  Tune X:\t{tune_x_min} -> {tune_x_max}, {tune_x_num}")
        print(f"  Tune Y:\t{tune_y_min} -> {tune_y_max}, {tune_y_num}")
        print(f"  Deltas:\t{delta_pz_str}")
        print(f"  Points:\t{n_points}")
        print()

    #----------Main----------#
    
    # Create outfile
    if write:
       
        # Check if otufile already exists
        if os.path.isfile(outfile):
            
            # User input to overwrite existing outfile
            do_overwrite = input(f"Outfile {outfile} already exists. Overwrite? (y/n) ")
            print()
            
            if do_overwrite == "y":
                pass
            
            else:
                print("Exiting")
                print()
                exit()
        
        # Create outfile and write header
        with open(outfile, 'w', newline='') as csv_file:
            csv_writer = csv.writer(csv_file)
            csv_writer.writerow(["_X_TUNES"] + [f" {tune_x:.{num_decimals}f}" for tune_x in tune_x_list])
            csv_writer.writerow(["_Y_TUNES"] + [f" {tune_y:.{num_decimals}f}" for tune_y in tune_y_list])
            csv_writer.writerow(["DELTA_PZ"] + [f" {pz:.3f}" for pz in delta_pz])
            csv_writer.writerow(["N_POINTS"] + [f" {n_points}"])
            csv_writer.writerow(["X/Y.(Qx_i).(Qy_j).(DELTA_m).(N_n)"])  
    
    if verbose:
        print("#------------------------------------#")
        print()
    
    # Create temporary directory
    subprocess.run(
        ["mkdir", "temp"]
    )
    
    # Create sub directories and populate them with unique param files
    for i in range(tune_x_num):
        
        # Create unique directory inside temp
        subprocess.run(["mkdir", f"temp/da_scan_{i}"])
        
        # Create unique param file
        job_params = f"temp/da_scan_{i}/params.json"
        
        params["output"]["dir"] = f"temp/da_scan_{i}"
        params["output"]["tag"] = f"{i}"
        params["tunes"]["x"]["min"] = tune_x_list[i]
        params["tunes"]["x"]["max"] = tune_x_list[i]
        params["tunes"]["x"]["num"] = 1
        
        with open(job_params, "w") as file:
            json.dump(params, file, indent=4)
            
    if verbose:
        print("Made Job Directories")
        print("  temp/")
        print("    da_scan_{i}/")
        print("      params.json")
        print()

            
    # Use htcondor python bindings to create submit object
    job = htcondor.Submit({
        "executable":                   "dynamic_aperture/sdcc_da_tune_scan.sh",
        "arguments":                    "-p temp/da_scan_$(ProcID)/params.json --sdcc $(ProcID)",
        "transfer_input_files":        f"dynamic_aperture/da_tune_scan.py, temp/da_scan_$(ProcID)/params.json, {init_file}, {lat_file}",
        "should_transfer_files":        "IF_NEEDED",
        "when_to_transfer_output":      "ON_EXIT",
        "preserve_relative_paths":      "True",
        "request_cpus":                 "1",
        "request_memory":               "1GB",
        "request_disk":                 "512MB",
        "log":                          "temp/da_scan_$(ProcID)/job.log",
        "output":                       "temp/da_scan_$(ProcID)/job.out",
        "error":                        "temp/da_scan_$(ProcID)/job.err"
    })

    # Submit jobs
    schedd = htcondor.Schedd()
    submit_result = schedd.submit(job, count=tune_x_num)
    
    if verbose:
        print("Submitted Jobs")
        print(f"  Cluster:\t{submit_result.cluster()}")
        print(f"  Count:\t{tune_x_num}")
        print()
<<<<<<< HEAD
    
    # Job Status:
    # 1 = Idle
    # 2 = Running
    # 3 = Removed
    # 4 = Completed
    # 5 = Held
    # 6 = Transferring Output
    # 7 = Suspended
    
    # Wait until the jobs are done lol
=======
        
    #if verbose:
    #    print("#------------------------------------#")
    #    print()
    
    # Wait until the jobs are done lol

    if verbose:
        print("Job Status")
        print("  Idle = .")
        print("  Running = +") 
        print("  Error = !")
        print("  Done = $")
        print()
    
    # Job Status:
    # 1 = Idle
    # 2 = Running
    # 3 = Removed
    # 4 = Completed
    # 5 = Held
    # 6 = Transferring Output
    # 7 = Suspended
    
>>>>>>> 4b66b58 (sdcc mode updates)
    jobs_done = False
    
    while not jobs_done:
        
<<<<<<< HEAD
        time.sleep(10)
        
        jobs = schedd.query(projection=['ProcID', 'JobStatus'])
        
        num_done = tune_x_num - len(jobs)
        
        job_statuses = [job["JobStatus"] for job in jobs]
        
        job_status_counts = Counter(job_statuses)
        
        if verbose:
            print("Job Status")
            print(f"  Num Idle:\t{job_status_counts['1']}")
            print(f"  Num Running:\t{job_status_counts['2']}")
            
            # Not sure removed jobs would stay in the schedd query?
            if job_status_counts["3"] > 0:
                print(f"  Num Removed:\t{job_status_counts['3']}")
                
            if job_status_counts["5"] > 0:
                print(f"  Num Held:\t{job_status_counts['5']}")
                
            if job_status_counts["7"] > 0:
                print(f"  Num Suspended:\t{job_status_counts['7']}")
            
            print(f"  Num Done:\t{num_done}")
            print()
        
        # Jobs are 'done' when none are idle or running
        # Potentially jobs could be held or suspended, but thats a bigger issue
        if job_status_counts['1'] == 0 and job_status_counts['2'] == 0:
            jobs_done = True
            
    # Job Held/Suspended/Etc handling
    
    # MAKE THIS AT SOME LATER POINT IN TIME BUT LIKE NOT RIGHT NOW CANT YOU SEE IM BUSY
    
    # Concat temp output files
=======
        time.sleep(1)
        
        jobs = schedd.query(projection=['ProcID', 'JobStatus'])
        job_statuses = [job["JobStatus"] for job in jobs]
        job_status_counts = Counter(job_statuses)

        # Jobs are 'done' when none are idle or running
        # This is ignoring the fact that jobs can be held/suspended
        # But I'll deal with that later

        num_idle = job_status_counts[1]
        num_running = job_status_counts[2]
        num_other = job_status_counts[3] + job_status_counts[4] + job_status_counts[5] + job_status_counts[6] + job_status_counts[7]
        num_done = tune_x_num - num_idle - num_running - num_other
        
        if num_idle  == 0 and num_running == 0:
            jobs_done = True

        # Neat little progress bar
        if verbose:

            bar_length = 100

            done_length = math.floor(num_done / tune_x_num * bar_length)
            running_length = math.floor(num_running / tune_x_num * bar_length)
            other_length = math.floor(num_other / tune_x_num * bar_length)
            idle_length = bar_length - done_length - running_length - other_length
            
            print(f"\r[{done_length*'$'}{other_length*'!'}{running_length*'+'}{idle_length*'.'}]", end="")

        if verbose and jobs_done:
            print()
            
    # Job Held/Suspended/Etc handling
    # MAKE THIS AT SOME LATER POINT IN TIME BUT LIKE NOT RIGHT NOW CANT YOU SEE IM BUSY
    
    # Concat temp output files
    if verbose and write:
        print("Concating Outfiles")
    
    if write:
        
        with open(outfile, 'a', newline='') as file:
            csv_writer = csv.writer(file)
            
            for i in range(tune_x_num):
                
                with open(f"temp/da_scan_{i}/{params['lattice']['base']}_{i}{params['output']['ext']}", 'r', newline='') as file:
                    csv_reader = csv.reader(file)
                        
                    for row in csv_reader:
                        csv_writer.writerow(row)
        
    if verbose and write:
        print(f"  Outfile:\t{outfile}")
        print()

    if verbose:
        print("DA Tune Scan Complete")
        print()
        print("/temp/ directory not removed!!!")
        print()
        print("Exiting")
        print()
>>>>>>> 4b66b58 (sdcc mode updates)
        
    # Delete temp folder (comment out for debugging/testing)
    # subprocess.run(["rm", "-r", "temp"])
