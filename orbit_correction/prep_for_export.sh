#!/bin/bash

infile_base="$1"

search="beginning\[d"
replace="!beginning\[d"

for i in $(seq 1001 1016)
do
    infile="${infile_base}_$i.bmad"

    if [ ! -f "$infile" ]; then
	echo "Infile $infile not found"
	exit 1
    fi
    
    outfile="to_sdcc/err_lat_seed_$i.bmad"
    
    if [ ! -f "$outfile" ]; then
	echo "Outfile $outfile not found"

	if [ ! -d "to_sdcc" ]; then
	    echo "Directory to_sdcc not found"
	    mkdir "to_sdcc"
	    echo "Made directory to_sdcc"
	fi

	touch "to_sdcc/err_lat_seed_$i.bmad"
	echo "Created outfile to_sdcc/err_lat_seed_$i.bmad"
    fi

    cp "$infile" "$outfile"
    echo "Copied $infile to $outfile"
    
    sed -i "s/$search/$replace/g" "$outfile"
    echo "Prepped file $outfile"
    echo ""
done
