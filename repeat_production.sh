#!/usr/bin/env bash
# Repeat two-hour production cycles, keeping each run in its own session folder.
set -euo pipefail
trap 'exit 130' INT
trap 'exit 143' TERM

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

while true; do
    session_base="session_prod_normal_$(date +%y%m%d_%H%M)"
    workdir="$session_base"
    suffix=1
    # Never reuse an existing folder: Commander clears its output directory.
    while [[ -e "$workdir" || -L "$workdir" ]]; do
        workdir="${session_base}_${suffix}"
        ((suffix += 1))
    done

    echo "Starting production cycle in $workdir"
    python test/cli_driver.py -r production -o fullzoom=1,tr_avg_shift=5,spectra_format=32bit \
        -w "$workdir" --dcb-cycle 7200
done
