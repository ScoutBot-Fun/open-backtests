#!/usr/bin/env bash
# ./run.sh check     recompute topics 001 and 004 from their data packs (under a minute)
# ./run.sh full      topic 001 from the raw public data (about 55 GB of downloads, 10 GB of disk)
set -euo pipefail
cd "$(dirname "$0")"
topic=topics/001-smart-money-consensus
case "${1:-check}" in
  check) out=data-pack/001; python3 topics/004-copy-at-the-order-book/analyze.py --out data-pack/004 ;;
  full)
    out=data/001
    python3 pipeline/polymarket/fetch.py --from 2026-05-01 --to 2026-10-26 --out data/base
    python3 $topic/study.py --data data/base --out $out ;;
  *) sed -n 2,3p "$0"; exit 1 ;;
esac
python3 $topic/analyze.py --out $out > /dev/null
python3 $topic/charts.py --out $out
echo "done: $out/results.json, fig1.svg, fig2.svg"
