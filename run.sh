#!/usr/bin/env bash
# ./run.sh check     recompute topics 001, 004 and 006 from their data packs (under a minute)
# ./run.sh ai        topic 005: fetch prices from Binance, rerun the programs, compare the scores (about two minutes)
# ./run.sh who-pays  topic 006, part 1, from the raw public data (about 3 GB of downloads)
# ./run.sh full      topic 001 from the raw public data (about 55 GB of downloads, 10 GB of disk)
set -euo pipefail
cd "$(dirname "$0")"
topic=topics/001-smart-money-consensus
case "${1:-check}" in
  check) out=data-pack/001; python3 topics/004-copy-at-the-order-book/analyze.py --out data-pack/004
    python3 topics/006-which-wallets-are-worth-copying/analyze.py --out data-pack/006 ;;
  who-pays)
    python3 pipeline/polymarket/fetch_recent.py --from 2026-11-01 --to 2026-12-20 --out data/recent
    exec python3 topics/006-which-wallets-are-worth-copying/who_pays.py --base data/recent --out data/006 ;;
  ai) exec python3 topics/005-does-ai-code-follow-the-order/reproduce.py ;;
  full)
    out=data/001
    python3 pipeline/polymarket/fetch.py --from 2026-05-01 --to 2026-10-26 --out data/base
    python3 $topic/study.py --data data/base --out $out ;;
  *) sed -n 2,5p "$0"; exit 1 ;;
esac
python3 $topic/analyze.py --out $out > /dev/null
python3 $topic/charts.py --out $out
echo "done: $out/results.json, fig1.svg, fig2.svg"
