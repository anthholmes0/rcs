import subprocess
import json
import htcondor2 as htcondor
import classad2 as classad

#-----------------------#
#     DA TUNE SCAN      #
#   SDCC ORCHESTRATOR   #
#-----------------------#

'''

Execute from rcs directory

'''

if __name__ == "__main__":
    
    with open("dynamic_aperture/default_params.json") as infile:
        params = json.load(infile)
    
    # Ensure sdcc_mode is true in default params
    assert(params["flags"]["sdcc_mode"] == True)

    # Files
    init_file = params["tao"]["init"]
    lat_file = params["lattice"]["dir"] + "/" + params["lattice"]["base"] + params["lattice"]["ext"]
    
  
    # X Tunes
    tune_x_min = params["tunes"]["x"]["min"]
    tune_x_max = params["tunes"]["x"]["max"]
    tune_x_num = params["tunes"]["x"]["num"]
    
    num_decimals = 6 # Hardcoded
    tune_x_list = [round(tune_x_min + (tune_x_max - tune_x_min) / tune_x_num * (i + 0.5), num_decimals) for i in range(tune_x_num)]
    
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

    # Submit job
    schedd = htcondor.Schedd()
    submit_result = schedd.submit(job, count=tune_x_num)
    print(f"jobs running on cluster {submit_result.cluster()}")
        
    # Wait until the jobs are done lol
        
        
    # Delete temp folder (comment out for debugging/testing)
    # subprocess.run(["rm", "-r", "temp"])
