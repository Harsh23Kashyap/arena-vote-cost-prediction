# Environment

Python 3.13.14 (requires-python >=3.12) through uv 0.11.31. Pins are in `pyproject.toml` and the full lock in `uv.lock` (numpy 2.2.6, scipy 1.15.3, pandas 2.2.3, pytest 8.3.5).

Fresh machine:

```
cd environment
uv sync --frozen
cd ..
uv run --project environment pytest -q tests
```

Input data (not stored in the package, no stated license):

- URL: https://storage.googleapis.com/arena_external_data/public/clean_battle_20240814_public.json
- Size 2,131,976,365 bytes; server md5 (x-goog-hash) base64 `WKYfKsp1twCFrRL6nO4OaA==`, hex `58a61f2aca75b70085ad12fa9cee0e68`; Last-Modified Fri, 16 Aug 2024 06:41:31 GMT.
- It is streamed once through `scripts/aggregate_battles.py`, which keeps only per-(model_a, model_b, outcome) counts and the md5 of the stream, written to `cache/arena/battles_20240814_agg.json` in the shared cache. The raw file is never written to disk.

```
cd <workspace>/toolkit && python3 -m prt heavy -- bash -c 'set -o pipefail; curl -sSL https://storage.googleapis.com/arena_external_data/public/clean_battle_20240814_public.json | python3 <pkg>/scripts/aggregate_battles.py <cache>/arena/battles_20240814_agg.json'
```

Check the printed `stream_md5_hex` against the hex md5 above.
