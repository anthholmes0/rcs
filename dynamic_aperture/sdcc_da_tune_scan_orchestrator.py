import subprocess
import json
import htcondor2 as htcondor
import classad2 as classad
import time
import sys
import os
import csv
from collections import Counter
#import signal

#-----------------------#
#     DA TUNE SCAN      #
#   SDCC ORCHESTRATOR   #
#-----------------------#

'''

Execute from ~/rcs/ directory

CL Arguments
-p <param_file>

TO DO

- Job Held/Suspended/Etc Handling (but does this ever happen?)

- Better /temp/ directory management

- SIGHUP handling (can just run with nohup instead?)

'''



if __name__ == "__main__":
    
    # SIGHUP Handling
    if hasattr(signal, "SIGHUP"):
        signal.signal(signal.SIGHUP, signal.SIG_IGN)
    
    # "Safe" print prevents program from crashing after a SIGHUP event
    def s_print((*args, **kwargs):
        try:
            print(*args, **kwargs, flush=True)
        except (BrokenPipeError, OSError):
            devnull = os.open(os.devnull, os.O_WRONLY)
            os.dup2(devnull, sys.stdout.fileno())
            os.dup2(devnull, sys.stderr.fileno())
            os.close(devnull)
    
    #----------INIT----------#
    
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
    da_file = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}{params['output']['ext']}"
    gamma_file = f"{params['output']['dir']}/{params['lattice']['base']}_{params['output']['tag']}_{params['output']['gamma_file']}{params['output']['ext']}"
  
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

    # Double check the user really wants writing disabled (idk why you'd want that tbh)
    if not write:

        s_print()
        do_write = input("File writing is disabled. Turn on? (y/n) ")

        if do_write == "y":
            write = True
            params["flags"]["write"] = True
    
    # Create DA File and Gamma File
    if write:
       
        # Check if DA File already exists
        if os.path.isfile(da_file):
            
            # User input to overwrite existing outfile
            s_print()
            do_overwrite = input(f"DA File '{da_file}' already exists. Overwrite? (y/n) ")
            
            if do_overwrite != "y":
                s_print()
                s_print("Go fix your param file")
                s_print()
                s_print("Exiting")
                s_print()
                exit(0)
        
        # Create DA File and Write Header
        with open(da_file, 'w', newline='') as csv_file:
            csv_writer = csv.writer(csv_file)
            csv_writer.writerow(["_X_TUNES"] + [f" {tune_x:.{num_decimals}f}" for tune_x in tune_x_list])
            csv_writer.writerow(["_Y_TUNES"] + [f" {tune_y:.{num_decimals}f}" for tune_y in tune_y_list])
            csv_writer.writerow(["DELTA_PZ"] + [f" {pz:.3f}" for pz in delta_pz])
            csv_writer.writerow(["N_POINTS"] + [f" {n_points}"])
            csv_writer.writerow(["X/Y.(Qx_i).(Qy_j).(DELTA_m).(N_n)"])

        # Create Gamma File and Write Header

        # No check for existence
        # The gamma file will only exist if the DA file exists, and if the DA file is being overwritten, then the gamma file might as well be overwritten too (its free)

        with open(gamma_file, 'w', newline='') as csv_file:
            csv_writer = csv.writer(csv_file)
            csv_writer.writerow(["_X_TUNES"] + [f" {tune_x:.{num_decimals}f}" for tune_x in tune_x_list])
            csv_writer.writerow(["_Y_TUNES"] + [f" {tune_y:.{num_decimals}f}" for tune_y in tune_y_list])
            csv_writer.writerow(["DELTA_PZ"] + [f" {pz:.3f}" for pz in delta_pz])
            csv_writer.writerow(["N_POINTS"] + [f" {n_points}"])
            csv_writer.writerow(["X/Y.(Qx_i).(Qy_j)"])

    if verbose:
        s_print()
        s_print("#------------------------------------#")
        s_print("#                                    #")
        s_print("#     DYNAMIC APERTURE TUNE SCAN     #")
        s_print("#                                    #")
        s_print("#------------------------------------#")
        s_print()
        s_print("Initializing Program")
        s_print(f"  Param File:\t{param_file}")
        s_print(f"  Init File:\t{init_file}")
        s_print(f"  Lat. File:\t{lat_file}")
        s_print("  -")
        s_print(f"  DA File:\t{da_file if write else '---'}")
        s_print(f"  Gamma File:\t{gamma_file if write else '---'}")
        s_print("  -")
        s_print(f"  Tune X:\t{tune_x_min} -> {tune_x_max}, {tune_x_num}")
        s_print(f"  Tune Y:\t{tune_y_min} -> {tune_y_max}, {tune_y_num}")
        s_print(f"  Deltas:\t{delta_pz_str}")
        s_print(f"  Points:\t{n_points}")
        s_print()
        s_print("#------------------------------------#")
        s_print()


    #----------MAIN----------#
    
    # Create temporary directory - NOTE this throws an error if ~/rcs/temp already exists, but the program still executes nominally
    subprocess.run(
        ["mkdir", "temp"]
    )

    # For clarity
    num_jobs = tune_x_num
    
    # Create sub directories and populate them with unique param files
    for i in range(num_jobs):
        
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
        s_print("Made Job Directories")
        s_print("  temp/")
        s_print("    da_scan_{i}/")
        s_print("      params.json")
        s_print()
            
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
    submit_result = schedd.submit(job, count=num_jobs)
    cluster_id = submit_result.cluster()
    
    if verbose:
        s_print("Submitted Jobs")
        s_print(f"  Cluster:\t{cluster_id}")
        s_print(f"  Count:\t{num_jobs}")
        s_print()
    
    # Wait until the jobs are done lol

    if verbose:
        s_print("Job Status")
        s_print("  Idle = .")
        s_print("  Running = +") 
        s_print("  Error = !")
        s_print("  Done = $")
        s_print()
    
    # Job Status:
    # 1 = Idle
    # 2 = Running
    # 3 = Removed
    # 4 = Completed
    # 5 = Held
    # 6 = Transferring Output
    # 7 = Suspended
    
    jobs_done = False
    
    while not jobs_done:
        
        time.sleep(1)
        
        jobs = schedd.query(constraint=f"ClusterID == {cluster_id}", projection=['ProcID', 'JobStatus'])
        job_statuses = [job["JobStatus"] for job in jobs]
        job_status_counts = Counter(job_statuses)

        # Jobs are 'done' when none are idle or running
        # This is ignoring the fact that jobs can be held/suspended
        # But I'll deal with that later

        num_idle = job_status_counts[1]
        num_running = job_status_counts[2]
        num_other = job_status_counts[3] + job_status_counts[4] + job_status_counts[5] + job_status_counts[6] + job_status_counts[7]
        num_done = num_jobs - num_idle - num_running - num_other
        
        if num_idle  == 0 and num_running == 0:
            jobs_done = True

        # Neat little progress bar
        if verbose:

            bar_length = 100

            idle_length = num_idle // (num_jobs * bar_length)
            running_length = num_running // (num_jobs * bar_length)
            other_length = num_other // (num_jobs * bar_length)
            done_length = bar_length - idle_length - running_length - other_length
            
            s_print(f"[{idle_length*'.'}{running_length*'+'}{other_length*'!'}{done_length*'$'}]", end="\r", flush=True)

        if verbose and jobs_done:
            s_print()
            
    # Job Held/Suspended/Etc handling
    # MAKE THIS AT SOME LATER POINT IN TIME BUT LIKE NOT RIGHT NOW CANT YOU SEE IM BUSY
    
    #----------EXIT----------#

    if verbose:
        s_print()
        s_print("DA Tune Scan Complete")
        s_print()
    
    # Concat temp DA Files and Gamma Files
    if write:
        
        # Concat DA Files
        with open(da_file, 'a', newline='') as outfile:
            csv_writer = csv.writer(outfile)
            
            for i in range(num_jobs):
                
                with open(f"temp/da_scan_{i}/{params['lattice']['base']}_{i}{params['output']['ext']}", 'r', newline='') as infile:
                    csv_reader = csv.reader(infile)
                    csv_writer.writerows(csv_reader)

                    #for row in csv_reader:
                    #    csv_writer.writerow(row)

        # Concat Gamma Files
        with open(gamma_file, 'a', newline='') as outfile:
            csv_writer = csv.writer(outfile)

            for i in range(num_jobs):

                with open(f"temp/da_scan_{i}/{params['lattice']['base']}_{i}_{params['output']['gamma_file']}{params['output']['ext']}", 'r', newline='') as infile:
                    csv_reader = csv.reader(infile)
                    csv_writer.writerows(csv_reader)
        
    if verbose and write:
        s_print(f"Wrote DA File:\t{da_file}")
        s_print()
        s_print(f"Wrote Gammas:\t{gamma_file}")
        s_print()

    # Remove temp directory
    #subprocess.run(
    #    ["rm", "-r", "temp"]
    #)

    if verbose:
        s_print("/temp/ directory not removed!!!")
        s_print()
        s_print("Exiting")
        s_print()
