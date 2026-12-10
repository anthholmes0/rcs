import numpy
import re
import sys

cc = 2.99792458e8   # speed of light m/s
me = 0.000510998928 # mass electron GeV
Circ = 1507.015 #3844.632973 #  circumference  [m]
G =  0.0011596  # electron G factor
T0 = Circ/cc
rho = 4.6247041E+01 #235 #8.87 # bending radius             # WHY IS THIS SO SMALL
DB_dt = 6.22 #29.5 #22.6 # T/s ramp rate for dipoles
alpha = DB_dt*rho*G*T0/(3.3357*me*2*numpy.pi)
 
#alpha = 41/(8000*2*numpy.pi)

infilename = str(sys.argv[1])
f = open(infilename,"r")
#alpha0 = (40.8489-0.907753)/(7794.57*2*numpy.pi)
#alpha = 0.000815547/10
print ("alpha=",alpha)
#print ("t =",(41-1.7)/(2*numpy.pi*alpha)*T0)
#exit(-1)




def Pol(W,alpha):
    Pf = 2*numpy.exp(-numpy.pi*W*W/(2*alpha))-1    
    return (Pf)




linecount = 0
P=1
for line in f:
    if linecount < 6:
        linecount = linecount +1
#        print line, linecount
    else:
        words = line.split()
 #       print (words[4])
        if float(words[0]) < 20.4 and float(words[0])>1.71:
            W=float(words[4])
           # if int(words[0])!=23:
            P*=Pol(W,alpha)
            
            if int(words[0])==11 or int(words[0]) == 22:
              print(words[0],P)


print( P)           
