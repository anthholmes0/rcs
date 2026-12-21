import subprocess
import json
from fileinput import FileInput

# Execute from rcs directory #

if __name__ == "__main__":
    
    with open("dynamic_aperture/default_params.json") as infile:
        params = json.load(infile)
    
    # Ensure sdcc_mode is true in default params
    assert(params["flags"]["sdcc_mode"] == True)
  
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
    
    # Loop over each x tune and do the thing
    for i in range(tune_x_num):
        
        # Create unique directory inside temp
        subprocess.run(["mkdir", f"temp/da_scan_{i+1}"])
        
        # Create unique param file
        params["output"]["dir"] = f"temp/da_scan_{i+1}"
        params["output"]["tag"] = ""
        params["tunes"]["x"]["min"] = tune_x_list[i]
        params["tunes"]["x"]["max"] = tune_x_list[i]
        params["tunes"]["x"]["num"] = 1
        
        with open(f"temp/da_scan_{i+1}/params.json", "w") as file:
            json.dump(params, file, indent=4)
        
        # Create unique submit file
        with open("dynamic_aperture/submit_da_tune_scan.sub", "r") as file:
            data = file.read()
            data = data.replace("dynamic_aperture/default_params.json", f"temp/da_scan_{i+1}/params.json")
            data = data.replace("job.log", f"temp/da_scan_{i+1}/job.log")
            data = data.replace("job.out", f"temp/da_scan_{i+1}/job.out")
            data = data.replace("job.err", f"temp/da_scan_{i+1}/job.err")
        
        with open(f"temp/da_scan_{i+1}/submit.sub", "w") as file:
            file.write(data)
        
        # Submit jobs to the cluster
        subprocess.run(
            ["condor_submit", f"temp/da_scan_{i+1}/submit.sub"]
        )
        
        # Wait until the jobs are done lol
        
        
    # Delete temp folder (comment out for debugging/testing)
    # subprocess.run(["rm", "-r", "temp"])