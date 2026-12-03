# Project: infini-gram-mini search over HPLT Czech corpus

## Goal
Build a lightweight web app for exact string / n-gram search over the HPLT 4 `ces_Latn` corpus using infini-gram-mini.

## Plan
1. Extract `text` field from JSONL and build FM-index with infini-gram-mini over HPLT 4 clean `ces_Latn` data
2. Move index to serving machine (original data not needed for serving)

## Key facts
- Full `ces_Latn` corpus: 384G characters (uncompressed text), 252G on disk (zstd), 117M docs, 131B tokens
- HPLT data format: JSONL with `text` field — infini-gram-mini reads `.jsonl.zst` natively, no pre-extraction needed
- Index is self-contained: once built, original corpus is not needed for serving
- Search is **exact match only** — no regex, no stemming, no semantic search
- Query returns: count of occurrences + document hits with KWIC context (up to 10,000 chars each side)
- Expected index size: ~115G (FM-index is ~44% of uncompressed text; here ~44% of 384G ≈ 170G, so 115G estimate may be optimistic — budget 200G)

## Data location (LUMI)
```
/appl/local/openeurollm/training/catalogue/hplt/4.0/clean/ces_Latn/
```
19 files: `5_1.jsonl.zst` (17G) through `10_1.jsonl.zst` (1.1G). All `.jsonl.zst`.

Counts (from `counts.json`):
- files: 19, documents: 117,324,028, characters: 384,235,238,644
- tokens: 131,905,209,533 (google/gemma-3-4b-it tokenizer)

## Storage (LUMI)
- **Working dir / scripts**: `/scratch/project_465002891/jhelcl/infinigram/`
- **Index output**: `/scratch/project_465002891/jhelcl/infinigram/hplt4-ces-index/`
- **Temp dir (suffix array build)**: `/flash/project_465002865/jhelcl/infinigram-tmp/` — NVMe, ~2.2T free; delete after build

## infini-gram-mini
- Paper: https://arxiv.org/abs/2506.12229
- Code: https://github.com/xuhaoxh/infini-gram-mini
- Docs: https://infini-gram-mini.readthedocs.io/en/latest/
- Supported query types: `count`, `find`, `get_doc_by_rank`

### Repository structure
```
infini-gram-mini/
├── sdsl/             vendored SDSL library (pre-built headers + libs)
├── parallel_sdsl/    parallel variant
├── nlohmann/         vendored JSON library
├── engine/           query engine (pybind11, for serving)
├── src/
│   ├── indexing.py   main indexer script
│   ├── cpp_indexing  pre-built C++ binary (575 KB)
│   ├── rust_indexing pre-built Rust binary (1.35 MB)
│   ├── construct.cpp source for C++ component
│   └── index_v2_*.py example workflows for DCLM, CC, Pile
├── environment.yml           Python 3.12 + gcc 11.2 (for indexing)
└── environment_parallel.yml  Python 3.12 + zstandard/numpy/tqdm
```

### Indexing pipeline (`src/indexing.py`)
```
python indexing.py \
  --data_dir  <dir with .jsonl.zst files> \
  --save_dir  <output index dir> \
  --temp_dir  <scratch for intermediate files> \
  --mem       <RAM budget in GiB> \
  --cpus      <CPU cores> \
  --ulimit    1048576
```
Pipeline steps:
1. `prepare()` — reads `.jsonl.zst`, extracts `text`, writes `text_data.sdsl` + `data_offset` + metadata equivalents (uses ≤50-file fast path since we have 19 files)
2. `rust_indexing make-part` — parallel SA partitioning across byte ranges
3. `rust_indexing merge` — merge partitions, generate BWT
4. `rust_indexing concat` — final SA/BWT files
5. `cpp_indexing` — final SDSL index compilation

Output files: `text_data.sdsl`, `data_offset`, `text_meta.sdsl`, `meta_offset`, `sa_data.sdsl`, `bwt_data.sdsl`, `sa_meta.sdsl`, `bwt_meta.sdsl`

### Build from source (if pre-built binaries don't work on LUMI)
```bash
# C++ binary — needs vendored sdsl/
cd infini-gram-mini/src
g++ -std=c++17 -I../sdsl/include -L../sdsl/lib construct.cpp -o cpp_indexing \
    -lsdsl -ldivsufsort -ldivsufsort64

# Rust binary — need rustup, then:
# (source not committed; pre-built binary is in src/rust_indexing)
```

### Python environment
```bash
# Load a Python module and create a venv
module load cray-python
python -m venv /scratch/project_465002891/jhelcl/infinigram/venv
source /scratch/project_465002891/jhelcl/infinigram/venv/bin/activate
pip install zstandard numpy tqdm
```

## Infrastructure
- Index building: LUMI, `standard` partition — exclusive nodes (128 cores, 256 GB RAM)
  - Use all resources: `--cpus 128 --mem 240` (leaves ~16 GB headroom for OS)
  - Algorithm spills intermediate files to flash temp dir beyond RAM budget
- Serving: separate machine; download index from LUMI after building
- LUMI project for compute/storage: `project_465002891`
- LUMI project for flash temp: `project_465002865`

## SLURM job (to be written)
- Partition: `standard`
- Time: 48h (conservative)
- Tasks: 1 node, 128 CPUs, 240 GB RAM
- Steps: (1) clone repo, create venv, install deps; (2) run indexing.py
