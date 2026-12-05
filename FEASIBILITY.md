# Feasibility

Checked 2026-12-01 on this laptop (Apple silicon, macOS 25.6, 24 GB free disk at the start).

## Tools

- uv 0.11.31; Python 3.13.14 picked by uv for requires-python >=3.12.
- numpy 2.2.6, scipy 1.15.3, pandas 2.2.3, pytest 8.3.5, all from wheels.
- curl (system) for the data stream.

## Install commands used

```
cd environment
uv init --bare --python 3.12 --name study-env
uv add numpy==2.2.6 scipy==1.15.3 pandas==2.2.3 pytest==8.3.5
```

Lockfile: environment/uv.lock (sha256 1b83e40fb5a842348d3cb3738999997953148709b306e4e81ad5f8c49d5da5c5).

## Pinned inputs

| Input | Revision | sha256 or md5 |
|---|---|---|
| clean_battle_20240814_public.json (streamed, not stored) | Last-Modified Fri, 16 Aug 2024 06:41:31 GMT; 2,131,976,365 bytes | md5 58a61f2aca75b70085ad12fa9cee0e68 (server x-goog-hash, matched by the stream) |
| cache/arena/battles_20240814_agg.json (derived counts) | produced by scripts/aggregate_battles.py | sha256 d20565e65e7b9c29135bb30743fc20cd67f55fabc846fea3fc433bb2703105ca |
| Paper source and PDF | arXiv 2501.07493v1 | listed in SOURCES.md |

## Preflight results

- Stream and aggregate: about 10 minutes, network bound (about 1.5 MB/s); 1,799,991 records read, 1,670,250 kept, output 1.2 MB. Log: results/data-prep/aggregate.log.
- Unit tests: 7 of 7 passed (tests/test_arena_sim.py, tests/test_runner_guards.py).
- Baseline run 2: 8 simulation cells plus 5 seed cells plus the clean fit in 4.5 seconds.
- Peak disk use by this package: under 5 MB plus the 1.2 MB cache file. The raw 2.1 GB file was never written.
- The extension (47 cells) is expected to take under 2 minutes; not run.
