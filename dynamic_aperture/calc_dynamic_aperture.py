
'''

----------------------------------------
        CURRENTLY UNUSED
----------------------------------------

'''

import json
import numpy as np
from pytao import Tao

# Returns an initialized Tao object
def init_tao(init_str):
    tao = Tao(init_str)
    return tao

# Calculates the Dynamic Aperture
def calc_da(tao):
    return tao.cmd("pipe dynamic_aperture")
