"""Stream the pretty-printed public battle file from stdin and keep only aggregated counts.

The 2.1 GB source is never stored. Output: one JSON with per (model_a, model_b, outcome) counts
under the FastChat filter (anony true, dedup_tag.sampled true), plus the md5 of every byte read
so the stream can be checked against the server's x-goog-hash.
"""
import hashlib
import json
import sys
from collections import Counter


def records(stream, md5):
    buf = []
    inside = False
    for raw in stream:
        md5.update(raw)
        line = raw.decode("utf-8")
        if not inside and line.startswith("    {"):
            inside, buf = True, [line]
        elif inside:
            buf.append(line)
            if line.startswith("    }"):
                inside = False
                yield json.loads("".join(buf).rstrip().rstrip(","))


def aggregate(stream):
    md5 = hashlib.md5()
    pairs = Counter()
    judges = set()
    seen = kept = 0
    for r in records(stream, md5):
        seen += 1
        if not r.get("anony") or not (r.get("dedup_tag") or {}).get("sampled", True):
            continue
        kept += 1
        judges.add(r.get("judge"))
        w = r["winner"]
        outcome = "tie" if w.startswith("tie") else w
        pairs[(r["model_a"], r["model_b"], outcome)] += 1
    return {
        "records_seen": seen,
        "records_kept": kept,
        "unique_judges_kept": len(judges),
        "stream_md5_hex": md5.hexdigest(),
        "rows": [[a, b, o, n] for (a, b, o), n in sorted(pairs.items())],
    }


if __name__ == "__main__":
    out = aggregate(sys.stdin.buffer)
    with open(sys.argv[1], "x") as f:
        json.dump(out, f)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}))
