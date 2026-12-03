#!/bin/bash
#SBATCH --job-name=hplt-ces-index
#SBATCH --partition=standard
#SBATCH --account=project_465002891
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=220G
#SBATCH --time=48:00:00
#SBATCH --output=logs/index_%j.out
#SBATCH --error=logs/index_%j.err

set -euo pipefail

WORK=/scratch/project_465002891/jhelcl/infinigram
SIF=/projappl/project_465002865/software/SW/container/PyTorch/2.7.1-rocm-6.2.4-python-3.12-singularity-20250827/lumi-pytorch-rocm-6.2.4-python-3.12-pytorch-v2.7.1-dockerhash-0d479e852886.sif
DATA=$WORK/data_4files
INDEX=$WORK/hplt4-ces-index-4files
TEMP=/flash/project_465002865/jhelcl/infinigram-tmp

mkdir -p "$INDEX" "$TEMP" "$WORK/logs"

MAX_NOFILE=$(ulimit -Hn)
ulimit -n "$MAX_NOFILE"

singularity exec \
    --bind "$WORK" \
    --bind "$DATA" \
    --bind "$TEMP" \
    --bind /appl/local/openeurollm/training/catalogue/hplt/4.0/clean/ces_Latn \
    --pwd "$WORK/infini-gram-mini/src" \
    "$SIF" \
    python3 indexing.py \
        --data_dir "$DATA" \
        --save_dir "$INDEX" \
        --temp_dir "$TEMP" \
        --mem 64 \
        --cpus 128 \
        --ulimit "$MAX_NOFILE"

# cpp_indexing is already called inside indexing.py; this is redundant
# module load PrgEnv-gnu
# "$WORK/infini-gram-mini/src/cpp_indexing" "$INDEX"

echo "Indexing complete. Cleaning up temp dir."
rm -rf "$TEMP"
echo "Done."
