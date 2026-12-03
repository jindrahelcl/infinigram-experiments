# infini-gram-mini over HPLT 4 ces_Latn — salvaged scripts

Salvaged from `/scratch/project_465002891/jhelcl/infinigram/` before purge. See `CLAUDE.md` for project notes.

- `build_index.slurm` — SLURM job running `infini-gram-mini/src/indexing.py` inside the LUMI PyTorch singularity container (last configured for the 4-file subset, `--mem 64`).
- `make_data_4files.sh` — recreates the `data_4files/` symlink dir used by the slurm job.
- `search.py` — interactive CLI: count + KWIC snippets via `InfiniGramMiniEngine`.
- `benchmark.py` — 100 Czech queries, `count()` latency over one/two shards.
- `bin/cpp_indexing` — locally rebuilt binary (830 KB; upstream pre-built one is 575 KB). Drop into `infini-gram-mini/src/` after re-cloning https://github.com/xuhaoxh/infini-gram-mini (upstream commit e628b09). No other changes were made to the upstream checkout.

Known failure modes from the last runs:
- `FileNotFoundError` on `data_4files/*.jsonl.zst`: symlink targets not resolvable inside the container.
- `OverflowError` in `build_sa_bwt` (`np.log2(0)`): step 1 is skipped if (empty) output files from a failed run already exist. Delete the index dir before rerunning.

Paths in the scripts are hardcoded to the old LUMI locations; update them if the working dir moves.
