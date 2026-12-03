#!/usr/bin/env python3
import sys, time, statistics
sys.path.insert(0, '/scratch/project_465002891/jhelcl/infinigram/infini-gram-mini/engine')
from src.engine import InfiniGramMiniEngine

IDX1 = '/scratch/project_465002891/jhelcl/infinigram/flash/hplt4-ces-index-4'
IDX2 = '/scratch/project_465002891/jhelcl/infinigram/flash/hplt4-ces-index-2'

QUERIES = [
    "Praha", "Brno", "Ostrava", "česky", "republika", "vláda", "zákon",
    "škola", "práce", "rodina", "město", "ulice", "dům", "auto", "čas",
    "rok", "den", "noc", "voda", "stát", "kraj", "obec", "lidé", "děti",
    "žena", "muž", "věk", "cena", "trh", "fond", "banka", "firma", "daň",
    "soud", "policie", "armáda", "zdraví", "nemoc", "léčba", "sport",
    "kultura", "umění", "hudba", "film", "kniha", "noviny", "zpráva",
    "volby", "strana", "ministr", "prezident", "parlament", "Evropa",
    "Německo", "Francie", "Slovensko", "Rusko", "Amerika", "svět",
    "ekonomika", "průmysl", "zemědělství", "energie", "životní prostředí",
    "vzdělání", "výzkum", "technologie", "internet", "telefon", "počítač",
    "bezpečnost", "migrace", "korupce", "reforma", "projekt", "plán",
    "smlouva", "dohoda", "konference", "setkání", "tisková konference",
    "podle zdrojů", "v rámci", "na základě", "v souvislosti", "v průběhu",
    "Česká republika", "Evropská unie", "Jihomoravský kraj", "hlavní město",
    "ve středu", "v pátek", "v sobotu", "na jaře", "v létě", "v zimě",
    "před rokem", "před dvěma lety", "v minulém roce", "v příštím roce",
]
assert len(QUERIES) == 100, len(QUERIES)

configs = {
    "both":     [IDX1, IDX2],
    "shard 1":  [IDX1],
    "shard 2":  [IDX2],
}

print(f"{'Config':<12} {'mean ms':>8} {'median ms':>10} {'min ms':>8} {'max ms':>8} {'p95 ms':>8}")
print("-" * 58)

for name, dirs in configs.items():
    engine = InfiniGramMiniEngine(index_dirs=dirs, load_to_ram=False, get_metadata=False)
    times = []
    for q in QUERIES:
        t0 = time.perf_counter()
        engine.count(q)
        times.append((time.perf_counter() - t0) * 1000)
    times.sort()
    p95 = times[int(0.95 * len(times))]
    print(f"{name:<12} {statistics.mean(times):>8.1f} {statistics.median(times):>10.1f} {min(times):>8.1f} {max(times):>8.1f} {p95:>8.1f}")
