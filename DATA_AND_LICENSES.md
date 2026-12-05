# Data and licenses

| Item | Source | License | In this repository |
|---|---|---|---|
| Our code (src/, scripts/, validate/, tests/, website/) | this study | MIT (LICENSE) | yes |
| Chatbot Arena public battles, 14 August 2024 | https://storage.googleapis.com/arena_external_data/public/clean_battle_20240814_public.json (2,131,976,365 bytes, md5 58a61f2aca75b70085ad12fa9cee0e68) | none stated at the URL | no. Only derived results are here: per-model vote counts, ranks, simulated climb costs and predictions. The raw file and the per-pair count file are not redistributed. |
| Paper | https://arxiv.org/abs/2501.07493v1 | arXiv license of the authors' choice | no; cited only, with reported numbers quoted |
| FastChat Bradley-Terry fit | https://github.com/lm-sys/FastChat, commit 587d5cfa1609a43d192cedb8441cac3c17db105d | Apache License 2.0 | no; used as the reference for a reimplementation, no code copied |
| Python packages (numpy, scipy, pandas, pytest) | PyPI, pinned in environment/uv.lock | their own licenses (BSD-3-Clause for numpy, scipy and pandas; MIT for pytest) | no; installed by uv |
| Vite, TypeScript | npm, pinned in website/package-lock.json | MIT, Apache License 2.0 | no; installed by npm |

To get the data, follow environment/README.md. It streams the file once and keeps only counts.
