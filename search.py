#!/usr/bin/env python3
import sys
import json
import time

sys.path.insert(0, '/scratch/project_465002891/jhelcl/infinigram/infini-gram-mini/engine')
from src.engine import InfiniGramMiniEngine

INDEXES = [
    '/scratch/project_465002891/jhelcl/infinigram/flash/hplt4-ces-index-4',
#    '/scratch/project_465002891/jhelcl/infinigram/flash/hplt4-ces-index-2',
]

engine = InfiniGramMiniEngine(index_dirs=INDEXES, load_to_ram=False, get_metadata=True)

print(f'Index loaded. Type a query and press Enter. Ctrl+C to exit.\n')

while True:
    try:
        query = input('> ').strip()
    except (KeyboardInterrupt, EOFError):
        break
    if not query:
        continue

    t0 = time.perf_counter()
    find = engine.find(query)
    t_find = (time.perf_counter() - t0) * 1000
    print(f'Count: {find["cnt"]}  [{t_find:.1f} ms]')

    if find['cnt'] == 0:
        continue

    for s, (lo, hi) in enumerate(find['segment_by_shard']):
        for rank in range(lo, min(lo + 3, hi)):
            t0 = time.perf_counter()
            result = engine.engine.get_doc_by_rank(s, rank, len(query.encode('utf-8')), 100)
            t_doc = (time.perf_counter() - t0) * 1000
            try:
                text_bytes = result.text.encode('utf-8')
            except UnicodeDecodeError as e:
                text_bytes = e.object
            meta = json.loads(result.metadata)
            needle_off = result.needle_offset
            query_bytes = query.encode('utf-8')
            left = text_bytes[:needle_off].decode('utf-8', errors='ignore')
            match = text_bytes[needle_off:needle_off + len(query_bytes)].decode('utf-8', errors='ignore')
            right = text_bytes[needle_off + len(query_bytes):].decode('utf-8', errors='ignore')
            print(f'\n  [{meta.get("path", "")} line {meta.get("linenum", "")}]  [{t_doc:.1f} ms]')
            print(f'  ...{left}\033[43m{match}\033[0m{right}...')
    print()
