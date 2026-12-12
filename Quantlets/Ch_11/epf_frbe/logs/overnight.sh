#!/bin/zsh
# LEAR joint, night of 4-5 December 2026: one BLAS thread per worker (set in run_epf.py), 6 workers, nice 15.
# Measured: about 110 s per (day, market) job single-threaded, 732 jobs, so about 4 hours. Resumes from lear_cache.
# Logs go to the session scratchpad (the shell may not write under ~/Documents).
L=/private/tmp/claude-501/-Users-danpele-Documents-Teaching/59314507-b17b-484f-b49f-f49f676e5b54/scratchpad/epf_logs
mkdir -p $L
cd "/Users/danpele/Documents/Teaching/AI TS/repo/Quantlets/Ch_11/epf_frbe"
target=$(date -j -f "%Y-%m-%d %H:%M" "$(date +%Y-%m-%d) 23:00" +%s)
now=$(date +%s); [ $target -gt $now ] && sleep $((target-now))
echo "start $(date)" > $L/lear_joint.log
EPF_WORKERS=6 nice -n 15 python3 -I run_epf.py lear 2>&1 | grep -v -i warn >> $L/lear_joint.log
nice -n 15 python3 -I evaluate.py 2>&1 | grep -v -i warn > $L/evaluate_final.log
echo "end $(date)" >> $L/lear_joint.log
