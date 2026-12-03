#!/bin/bash
# Recreate data_4files/: symlinks to 4 of the HPLT 4 ces_Latn shards (subset used for test indexing).
# NOTE: the indexing job runs in singularity; symlink targets must be bound into the container
# (job 19129795 failed with FileNotFoundError on these symlinks).
set -euo pipefail
SRC=/appl/local/openeurollm/training/catalogue/hplt/4.0/clean/ces_Latn
DST=${1:-/scratch/project_465002891/jhelcl/infinigram/data_4files}
mkdir -p "$DST"
for f in 5_1 6_1 7_1 8_1; do ln -sfn "$SRC/$f.jsonl.zst" "$DST/$f.jsonl.zst"; done
