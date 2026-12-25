"""Draw the figures as SVG from results.json (no plotting library, text stays selectable)."""
import argparse
import json
import pathlib

INK, SOFT, GRID, BLUE, GREY = "#191919", "#666666", "#e4e4e4", "#257de0", "#a6a6a6"


def frame(title, sub, rows, lo, hi, step, note):
    """Horizontal dot-and-whisker chart. rows: (label, small label, [mean, lo, hi], colour, band or None)."""
    w, left, right, top, rh = 760, 210, 90, 92, 58
    h = top + rh * len(rows) + 66
    x = lambda v: left + (v - lo) / (hi - lo) * (w - left - right)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="system-ui,\'Noto Sans TC\',\'PingFang TC\',\'Microsoft JhengHei\',\'WenQuanYi Zen Hei\',sans-serif" role="img" aria-label="{title}">',
         f'<rect width="{w}" height="{h}" fill="#fff"/>',
         f'<text x="24" y="34" font-size="19" font-weight="600" fill="{INK}">{title}</text>',
         f'<text x="24" y="58" font-size="13" fill="{SOFT}">{sub}</text>']
    bottom = top + rh * len(rows)
    v = lo
    while v <= hi + 1e-9:
        zero = abs(v) < 1e-9
        o.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top - 8}" y2="{bottom}" stroke="{SOFT if zero else GRID}" stroke-width="1"/>')
        o.append(f'<text x="{x(v):.1f}" y="{bottom + 18}" font-size="12" text-anchor="middle" fill="{SOFT}">{v:+.0f}%</text>'.replace("+0%", "0%"))
        v += step
    for i, (label, small, (m, a, b), colour, band) in enumerate(rows):
        y = top + rh * i + rh / 2 - 4
        o.append(f'<text x="24" y="{y - 1:.0f}" font-size="15" fill="{INK}">{label}</text><text x="24" y="{y + 17:.0f}" font-size="12" fill="{SOFT}">{small}</text>')
        if band:
            o.append(f'<rect x="{x(band[0]):.1f}" y="{y - 13:.0f}" width="{x(band[1]) - x(band[0]):.1f}" height="26" rx="4" fill="#e9e9e9"/>')
        o.append(f'<line x1="{x(a):.1f}" x2="{x(b):.1f}" y1="{y}" y2="{y}" stroke="{colour}" stroke-width="2"/><circle cx="{x(m):.1f}" cy="{y}" r="6" fill="{colour}" stroke="#fff" stroke-width="2"/>')
        o.append(f'<text x="{w - 24}" y="{y + 5:.0f}" font-size="15" font-weight="600" text-anchor="end" fill="{INK}">{m:+.1f}%</text>')
    o.append(f'<text x="24" y="{h - 14}" font-size="12" fill="{SOFT}">{note}</text></svg>')
    return "\n".join(o)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=pathlib.Path, required=True)
    out = p.parse_args().out
    r = json.loads((out / "results.json").read_text())
    pct = lambda t: [100 * v for v in t]
    name = {"1": "跟第一個", "2": "等第二個", "3": "等第三個"}
    rows = [(name[k], f"{int(r['levels'][k]['n']):,} 筆", pct(r["levels"][k]["ret"]), BLUE if k == "3" else GREY,
             (100 * r["random"][k]["lo"], 100 * r["random"][k]["hi"])) for k in name]
    (out / "fig1.svg").write_text(frame("等到第三個聰明錢才跟，報酬沒有明顯變好", "每筆同金額、扣手續費、抱到結算的平均報酬；橫線是 95% 區間",
        rows, -8, 6, 2, "灰底：把聰明錢換成隨機活躍錢包，20 次抽樣的範圍。2026-07-01 到 10-26，Polymarket。"))
    months = r["by"]["fold"]
    rows = [(f"{int(k[5:7])} 月", f"等第三個 {int(v['3']['n']):,} 筆", pct(v["3"]["diff"]), GREY, None) for k, v in months.items()]
    rows.append(("四個月合計", f"等第三個 {int(r['levels']['3']['n']):,} 筆", pct(r["primary"]), BLUE, None))
    (out / "fig2.svg").write_text(frame("四個月裡沒有一個月，差距清楚離開 0", "「等第三個」減「跟第一個」的平均報酬差（百分點）；橫線是 95% 區間",
        rows, -20, 15, 5, "區間跨過 0，代表看不出哪個做法比較好。"))


if __name__ == "__main__":
    main()
