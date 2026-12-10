import numpy as np
from pytao import Tao
import sys
import scipy.constants
#from matplotlib import pyplot as plt

# Define constant
pi = scipy.constants.pi

# Run with:
# import python_program_scan
# python_program_scan.do_scan()

def get_last_good_location(state_arr):
    """ Get last location in state arr that is good.
        (Technically, the number of entries equal to one before 1st that isn't.)"""
    max_alive = 0

    for i in range(len(state_arr)):
        if(state_arr[i] != 1):
            break
        else:
            max_alive = max_alive + 1

    return max_alive

""" Put in full misalignments and do full correction.
"""

num_iter = 3
fix_orbit = 1

# Get command line inputs
if(len(sys.argv) >= 4):
    lat_name = sys.argv[1]
    tune_x = float(sys.argv[2])
    tune_y = float(sys.argv[3])
    tune_x_2pi = 2.*pi*tune_x
    tune_y_2pi = 2.*pi*tune_y
else:
    raise RuntimeError("Need to specify lattice file and nominal tunes!!!")

# Start up pytao
# Use this first to avoid issues with tao not existing if the later initialization fails.
tao = Tao()

print("pre-initialization")
# Start up pytao with correct lattice, init, and startup files.
temp_str = "-init tao_opt_test_corrector_limits_ignore_septum.init -lat " + lat_name + " -startup startup_bpm_err_seeded.txt"
print(temp_str)
try:
    tao = Tao(temp_str)
except Exception as ex:
    print("Exception handled:", ex)
print("post-initialization")

# Set target tune_x.
try:
    temp_str = "set dat tunes[1]|meas = " + str(tune_x_2pi)
    tao.cmd(temp_str)
except Exception as ex:
    print("Exception handled:", ex)

# Set target tune_y.
try:
    temp_str = "set dat tunes[2]|meas = " + str(tune_y_2pi)
    tao.cmd(temp_str)
except Exception as ex:
    print("Exception handled:", ex)

# Turn off RF to avoid some issues with optimizer.
try:
    tao.cmd("set glo rf_on = F")
except Exception as ex:
    print("Exception handled:", ex)

# Is there something about the lattice that needs to be improved?
needs_work = 1

# Does the orbit close?
# If we aren't fixing the orbit, assume it does.
if(fix_orbit):
    not_closed = 1
else:
    not_closed = 0

# Count how many times we start the optimization cycle; if too many, give up.
count_iter = 0

# Run through the optimization loop until things are fixed or we give up.
while(needs_work and count_iter < num_iter):

    # Set up for orbit optimization
    try:
        tao.cmd("veto var *")
    except Exception as ex:
        print("Exception handled:", ex)
    
    try:
        tao.cmd("veto dat *")
    except Exception as ex:
        print("Exception handled:", ex)
    
    try:
        tao.cmd("use var *kick*")
    except Exception as ex:
        print("Exception handled:", ex)
   
    # Leave out the data to be used; this will be added later.

    count_iter = count_iter + 1  # count how many times we start the loop; will give up if too many times.
    prev_max_alive = 0  # So we know if we are advancing the good orbit; else, give up.
    # "Thread the needle" for the (initially open) lattice.
    while(not_closed and fix_orbit and count_iter < num_iter):

        # To see how far we are alive.
        state_arr = tao.lat_list("quadrupole::*", "orbit.state")
        max_alive = get_last_good_location(state_arr)

        # Reset optimizer for orbit optimization.
        try:
            tao.cmd("veto var *")
        except Exception as ex:
            print("Exception handled:", ex)
        
        try:
            tao.cmd("veto dat *")
        except Exception as ex:
            print("Exception handled:", ex)
        
        try:
            tao.cmd("use var *kick*")
        except Exception as ex:
            print("Exception handled:", ex)


        # Optimize the folks who are alive until we thread the needle fully.
        while(max_alive < len(state_arr) and count_iter < num_iter):
            print("started")
            print("started")
            print("started")
            print("started")
            print("started")
            print("started")
            print("started")
            print("started")
            print("started")
            print("started")

            # If we get stuck in a rut, change all kickers a bit to get out of it.
            # Also increment count of how many times we restart.
            if(max_alive <= prev_max_alive):
                print("incremented")
                print("incremented")
                print("incremented")
                print("incremented")
                print("incremented")
                print("incremented")
                print("incremented")
                print("incremented")
                print("incremented")
                print("incremented")
                count_iter = count_iter + 1
                try:
                    tao.cmd("change var *kick*|model 1.e-4*ran_gauss(2.5)")
                except Exception as ex:
                    print("Exception handled:", ex)

                # To see how far we are alive.
                state_arr = tao.lat_list("quadrupole::*", "orbit.state")
                max_alive = get_last_good_location(state_arr)
                print("New/old max alive:", max_alive, prev_max_alive)


            prev_max_alive = max_alive

            # Use good BPMs
            temp_str = "use dat orbit.x[1:" + str(max_alive) + "]"
            try:
                tao.cmd(temp_str)
            except Exception as ex:
                print("Exception handled:", ex)
        
            temp_str = "use dat orbit.y[1:" + str(max_alive) + "]"
            try:
                tao.cmd(temp_str)
            except Exception as ex:
                print("Exception handled:", ex)

            try:
                tao.cmd("use dat corr*")
            except Exception as ex:
                print("Exception handled:", ex)
       
            try:
                tao.cmd("run")
            except Exception as ex:
                print("Exception handled:", ex)

            # Zero correctors which don't see beam
            state_arr = tao.lat_list("cor*", "orbit.state")
            max_alive = get_last_good_location(state_arr)

            if(max_alive < len(state_arr)):

                temp_str = "set var h_kickers[" + str(max_alive+1) + ":]|model = 0"
                try:
                    tao.cmd(temp_str)
                except Exception as ex:
                    print("Exception handled:", ex)
  
                temp_str = "set var v_kickers[" + str(max_alive+1) + ":]|model = 0"
                try:
                    tao.cmd(temp_str)
                except Exception as ex:
                    print("Exception handled:", ex)
      
            # To see how far we are alive.
            state_arr = tao.lat_list("quadrupole::*", "orbit.state")
            max_alive = get_last_good_location(state_arr)

        if(count_iter <= num_iter):

            # Do last round to match the initial and final orbits
            try:
                tao.cmd("use dat orbit")
            except Exception as ex:
                print("Exception handled:", ex)
       
            try:
                tao.cmd("use dat corr*")
            except Exception as ex:
                print("Exception handled:", ex)

            try:
                tao.cmd("run")
            except Exception as ex:
                print("Exception handled:", ex)

            # To see how far we are alive.
            state_arr = tao.lat_list("quadrupole::*", "orbit.state")
            max_alive = get_last_good_location(state_arr)

            # Now fix phase advance across ring
            # If we still have a closed lattice.
            if(max_alive < len(state_arr)):

                try:
                    tao.cmd("veto var *")
                except Exception as ex:
                    print("Exception handled:", ex)
                
                try:
                    tao.cmd("veto dat *")
                except Exception as ex:
                    print("Exception handled:", ex)
 
                try:
                    tao.cmd("use var quadrupoles")
                except Exception as ex:
                    print("Exception handled:", ex)
                
                try:
                    tao.cmd("use dat tunes")
                except Exception as ex:
                    print("Exception handled:", ex)
  
                try:
                    tao.cmd("run")
                except Exception as ex:
                    print("Exception handled:", ex)
  
                # To see how far we are alive.
                state_arr = tao.lat_list("quadrupole::*", "orbit.state")
                max_alive = get_last_good_location(state_arr)
       
            print("Number of good BPMs:", max_alive)
       
            if(max_alive == len(state_arr)):
                not_closed = 0
                print("success")
                print("success")
                print("success")
                print("success")
                print("success")
                print("success")
                print("success")
                print("success")
                print("success")
                print("success")
            else:
                print("Failure")
                print("Failure")
                print("Failure")
                print("Failure")
                print("Failure")
                print(count_iter)
                print("Failure")
                print("Failure")
                print("Failure")
                print("Failure")
                print("Failure")
   

    if(count_iter <= num_iter):
        print("Broke out of the loop")
        try:
            tao.cmd("cut")
        except Exception as ex:
            print("Exception handled:", ex)

    # To see how far we are alive.
    state_arr = tao.lat_list("quadrupole::*", "orbit.state")
    max_alive = get_last_good_location(state_arr)

    print("Number of good BPMs:", max_alive)

    if(max_alive == len(state_arr) and count_iter <= num_iter):
        needs_work = 0
        print("success2")
        print("success2")
        print("success2")
        print("success2")
        print("success2")
        print("success2")
        print("success2")
        print("success2")
        print("success2")
        print("success2")
    else:
        needs_work = 1
        not_closed = 1
        # re-open lattice
        try:
            tao.cmd("cut")
        except Exception as ex:
            print("Exception handled:", ex)

        print("Failure2")
        print("Failure2")
        print("Failure2")
        print("Failure2")
        print("Failure2")
        print("Failure2")
        print("Failure2")
        print("Failure2")
        print("Failure2")
        print("Failure2")

    # Final run to make good closed orbit
    if(needs_work == 0 and count_iter <= num_iter and fix_orbit):
        try:
            tao.cmd("veto var *")
        except Exception as ex:
            print("Exception handled:", ex)
        
        try:
            tao.cmd("veto dat *")
        except Exception as ex:
            print("Exception handled:", ex)
        
        try:
            tao.cmd("use var *kick*")
        except Exception as ex:
            print("Exception handled:", ex)

        try:
            tao.cmd("use dat orbit")
        except Exception as ex:
            print("Exception handled:", ex)
       
        try:
            tao.cmd("use dat corr*")
        except Exception as ex:
            print("Exception handled:", ex)

        try:
            tao.cmd("use dat good*")
        except Exception as ex:
            print("Exception handled:", ex)
       
        try:
            tao.cmd("run")
        except Exception as ex:
            print("Exception handled:", ex)

        # To see how far we are alive.
        state_arr = tao.lat_list("quadrupole::*", "orbit.state")
        max_alive = get_last_good_location(state_arr)

        print("Number of good BPMs:", max_alive)

        if(max_alive == len(state_arr)):
            needs_work = 0
            print("success3")
            print("success3")
            print("success3")
            print("success3")
            print("success3")
            print("success3")
            print("success3")
            print("success3")
            print("success3")
            print("success3")
        else:
            needs_work = 1
            not_closed = 1
            # Re-open lattice
            try:
                tao.cmd("cut")
            except Exception as ex:
                print("Exception handled:", ex)

            print("Failure3")
            print("Failure3")
            print("Failure3")
            print("Failure3")
            print("Failure3")
            print("Failure3")
            print("Failure3")
            print("Failure3")
            print("Failure3")
            print("Failure3")

    # Set tunes
    if(needs_work == 0 and count_iter <= num_iter):
        try:
            temp_str = "set tune " + str(tune_x) + " " + str(tune_y)
            tao.cmd(temp_str)
        except Exception as ex:
            print("Exception handled:", ex)

        # To see how far we are alive.
        state_arr = tao.lat_list("quadrupole::*", "orbit.state")
        max_alive = get_last_good_location(state_arr)

        print("Number of good BPMs:", max_alive)

        if(max_alive == len(state_arr)):
            needs_work = 0
            print("success4")
            print("success4")
            print("success4")
            print("success4")
            print("success4")
            print("success4")
            print("success4")
            print("success4")
            print("success4")
            print("success4")
        else:
            needs_work = 1
            not_closed = 1
            # Re-open lattice
            try:
                tao.cmd("cut")
            except Exception as ex:
                print("Exception handled:", ex)

            print("Failure4")
            print("Failure4")
            print("Failure4")
            print("Failure4")
            print("Failure4")
            print("Failure4")
            print("Failure4")
            print("Failure4")
            print("Failure4")
            print("Failure4")


    # Fix chromaticity.
    if(needs_work == 0 and count_iter <= num_iter):
        print("Starting chromaticity correction")
        try:
            tao.cmd("veto var *")
        except Exception as ex:
            print("Exception handled:", ex)

        try:
            tao.cmd("veto dat *")
        except Exception as ex:
            print("Exception handled:", ex)

        try:
            tao.cmd("use var sextupoles")
        except Exception as ex:
            print("Exception handled:", ex)

        try:
            tao.cmd("use dat chrom")
        except Exception as ex:
            print("Exception handled:", ex)

        try:
            tao.cmd("run")
        except Exception as ex:
            print("Exception handled:", ex)

        # Do again for good measure, since fast fo fix chromaticity.
        try:
            tao.cmd("run")
        except Exception as ex:
            print("Exception handled:", ex)


        # To see how far we are alive.
        state_arr = tao.lat_list("quadrupole::*", "orbit.state")
        max_alive = get_last_good_location(state_arr)

        print("Number of good BPMs:", max_alive)

        if(max_alive == len(state_arr)):
            needs_work = 0
            print("success5")
            print("success5")
            print("success5")
            print("success5")
            print("success5")
            print("success5")
            print("success5")
            print("success5")
            print("success5")
            print("success5")
        else:
            needs_work = 1
            not_closed = 1
            # Re-open lattice
            try:
                tao.cmd("cut")
            except Exception as ex:
                print("Exception handled:", ex)

            print("Failure5")
            print("Failure5")
            print("Failure5")
            print("Failure5")
            print("Failure5")
            print("Failure5")
            print("Failure5")
            print("Failure5")
            print("Failure5")
            print("Failure5")


# Turn on RF again before writing.
try:
    tao.cmd("set glo rf_on = T")
except Exception as ex:
    print("Exception handled:", ex)

# Now done with optimization (either succeeded or have given up)
tao.cmd("write bmad temp.bmad")

tao.cmd("exit")

