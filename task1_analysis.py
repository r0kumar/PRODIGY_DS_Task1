"""Task-01: World Bank 2024 Population Bar Chart & Histogram (stdlib only)."""

import csv, html, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "API_SP.POP.TOTL_DS2_en_csv_v2_38144.csv"
META = BASE / "Metadata_Country_API_SP.POP.TOTL_DS2_en_csv_v2_38144.csv"
OUT = BASE / "charts"
YEAR = "2024"

COLORS = ["#2563EB", "#7C3AED", "#059669", "#0891B2", "#D97706", "#DC2626", "#4F46E5"]
SHORT = {
    "Middle East, North Africa, Afghanistan & Pakistan": "MENA, Afgh. & Pak.",
    "Latin America & Caribbean": "Latin America & Carib.",
}


def fmt(v: float) -> str:
    if v >= 1e9:
        return f"{v / 1e9:.2f}B"
    if v >= 1e6:
        return f"{v / 1e6:.2f}M"
    return f"{v / 1e3:.1f}K" if v >= 1e3 else f"{v:.0f}"


def load_countries() -> tuple[list[dict], int]:
    with META.open(encoding="utf-8-sig", newline="") as f:
        regions = {r["Country Code"].strip(): r["Region"].strip() for r in csv.DictReader(f)}

    rows, skipped = [], 0
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        for _ in range(4):
            next(f)
        for r in csv.DictReader(f):
            reg = regions.get(r["Country Code"].strip(), "")
            if not reg:
                skipped += 1
                continue
            if val := r.get(YEAR, "").strip():
                rows.append({"name": r["Country Name"].strip(), "region": reg, "pop": float(val)})
    return rows, skipped


def svg_wrap(w: int, h: int, title: str, subtitle: str, body: list[str]) -> str:
    head = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        'style="font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:#fff">',
        f'<rect width="{w}" height="{h}" rx="12" fill="#fff" stroke="#E2E8F0"/>',
        f'<text x="48" y="42" font-size="20" font-weight="700" fill="#0F172A">{html.escape(title)}</text>',
        f'<text x="48" y="65" font-size="13" fill="#64748B">{html.escape(subtitle)}</text>',
    ]
    return "\n".join(head + body + ["</svg>"])


def make_bar_chart(rows: list[dict], total: float) -> str:
    pop_by_reg, cnt_by_reg = defaultdict(float), Counter()
    for r in rows:
        pop_by_reg[r["region"]] += r["pop"]
        cnt_by_reg[r["region"]] += 1

    items = sorted(pop_by_reg.items(), key=lambda x: x[1], reverse=True)
    w, h, l, r, t, b, ymax = 920, 480, 76, 34, 96, 108, 2.6e9
    pw, ph = w - l - r, h - t - b
    body = []

    for tick in [0, 0.5e9, 1e9, 1.5e9, 2e9, 2.5e9]:
        y = t + ph - tick / ymax * ph
        body.append(f'<line x1="{l}" y1="{y:.1f}" x2="{w-r}" y2="{y:.1f}" stroke="#E2E8F0"/>')
        body.append(f'<text x="{l-10}" y="{y+4:.1f}" font-size="12" fill="#64748B" text-anchor="end">{"0" if tick == 0 else f"{tick/1e9:.1f}B"}</text>')

    step = pw / len(items)
    bw = step * 0.62
    for i, (reg, pop) in enumerate(items):
        x = l + i * step + (step - bw) / 2
        bh = pop / ymax * ph
        y, cx = t + ph - bh, x + bw / 2
        lbl = SHORT.get(reg, reg)
        body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="5" fill="{COLORS[i]}"><title>{html.escape(reg)}: {pop:,.0f}</title></rect>')
        body.append(f'<text x="{cx:.1f}" y="{y-18:.1f}" font-size="12" font-weight="700" fill="#0F172A" text-anchor="middle">{fmt(pop)}</text>')
        body.append(f'<text x="{cx:.1f}" y="{y-5:.1f}" font-size="10.5" fill="#64748B" text-anchor="middle">{pop/total*100:.1f}% · n={cnt_by_reg[reg]}</text>')
        if " & " in lbl and len(lbl) > 14:
            p1, p2 = lbl.split(" & ", 1)
            body.append(f'<text x="{cx:.1f}" y="{t+ph+22}" font-size="11" fill="#334155" text-anchor="middle">{html.escape(p1)} &amp;</text>')
            body.append(f'<text x="{cx:.1f}" y="{t+ph+36}" font-size="11" fill="#334155" text-anchor="middle">{html.escape(p2)}</text>')
        else:
            body.append(f'<text x="{cx:.1f}" y="{t+ph+24}" font-size="11" fill="#334155" text-anchor="middle">{html.escape(lbl)}</text>')

    body.append(f'<line x1="{l}" y1="{t+ph}" x2="{w-r}" y2="{t+ph}" stroke="#94A3B8" stroke-width="1.2"/>')
    body.append(f'<text x="22" y="{t+ph/2:.1f}" font-size="12" font-weight="600" fill="#475569" text-anchor="middle" transform="rotate(-90 22 {t+ph/2:.1f})">Total Population (2024)</text>')
    return svg_wrap(w, h, "2024 Total Population by World Bank Region", f"Categorical distribution across {len(rows)} countries (aggregates excluded) | Source: World Bank SP.POP.TOTL", body)


def make_histogram(rows: list[dict], mean: float, median: float) -> str:
    w, h, l, r, t, b = 920, 460, 70, 38, 100, 86
    pw, ph = w - l - r, h - t - b
    lo_e, hi_e, step_e, ymax = 3.5, 9.5, 0.5, 50
    bins = [0] * int((hi_e - lo_e) / step_e)
    for row in rows:
        idx = max(0, min(len(bins) - 1, int((math.log10(row["pop"]) - lo_e) / step_e)))
        bins[idx] += 1

    body = []
    for tick in range(0, ymax + 1, 10):
        y = t + ph - tick / ymax * ph
        body.append(f'<line x1="{l}" y1="{y:.1f}" x2="{w-r}" y2="{y:.1f}" stroke="#E2E8F0"/>')
        body.append(f'<text x="{l-10}" y="{y+4:.1f}" font-size="11.5" fill="#64748B" text-anchor="end">{tick}</text>')

    bw = pw / len(bins)
    for i, cnt in enumerate(bins):
        x, bh = l + i * bw, cnt / ymax * ph
        y = t + ph - bh
        lo, hi = 10 ** (lo_e + i * step_e), 10 ** (lo_e + (i + 1) * step_e)
        body.append(f'<rect x="{x+2:.1f}" y="{y:.1f}" width="{bw-4:.1f}" height="{bh:.1f}" rx="3" fill="#2563EB" opacity="0.88"><title>{fmt(lo)}–{fmt(hi)}: {cnt}</title></rect>')
        if cnt:
            body.append(f'<text x="{x+bw/2:.1f}" y="{y-6:.1f}" font-size="11.5" font-weight="700" fill="#1E293B" text-anchor="middle">{cnt}</text>')

    for exp, lbl in {4: "10K", 5: "100K", 6: "1M", 7: "10M", 8: "100M", 9: "1B"}.items():
        tx = l + (exp - lo_e) / (hi_e - lo_e) * pw
        body.append(f'<text x="{tx:.1f}" y="{t+ph+22}" font-size="11.5" fill="#334155" text-anchor="middle">{lbl}</text>')

    for val, label, color, bg, dx in [(median, "Median", "#059669", "#ECFDF5", -104), (mean, "Mean", "#DC2626", "#FEF2F2", 6)]:
        x = l + (math.log10(val) - lo_e) / (hi_e - lo_e) * pw
        body.append(f'<line x1="{x:.1f}" y1="{t}" x2="{x:.1f}" y2="{t+ph}" stroke="{color}" stroke-width="2" stroke-dasharray="6,4"/>')
        body.append(f'<rect x="{x+dx:.1f}" y="{t+6}" width="98" height="22" rx="4" fill="{bg}" stroke="{color}"/>')
        body.append(f'<text x="{x+dx+49:.1f}" y="{t+21}" font-size="11" font-weight="700" fill="{color}" text-anchor="middle">{label}: {fmt(val)}</text>')

    body.append(f'<line x1="{l}" y1="{t+ph}" x2="{w-r}" y2="{t+ph}" stroke="#94A3B8" stroke-width="1.2"/>')
    body.append(f'<text x="{l+pw/2:.1f}" y="{h-34}" font-size="12.5" font-weight="600" fill="#475569" text-anchor="middle">Population in 2024 (log₁₀ scale)</text>')
    body.append(f'<text x="22" y="{t+ph/2:.1f}" font-size="12" font-weight="600" fill="#475569" text-anchor="middle" transform="rotate(-90 22 {t+ph/2:.1f})">Number of Countries</text>')
    return svg_wrap(w, h, "Distribution of Country Populations in 2024 (Log-Scale Histogram)", f"Continuous variable across {len(rows)} countries | Mean ({fmt(mean)}) is {mean/median:.1f}× Median ({fmt(median)})", body)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows, skipped = load_countries()
    pops = [r["pop"] for r in rows]
    total, mean, median = sum(pops), statistics.mean(pops), statistics.median(pops)

    (OUT / "population_by_region_bar.svg").write_text(make_bar_chart(rows, total), encoding="utf-8")
    (OUT / "population_distribution_histogram.svg").write_text(make_histogram(rows, mean, median), encoding="utf-8")

    print(f"Countries: {len(rows)} ({skipped} aggregates excluded)")
    print(f"Total: {total:,.0f} | Mean: {mean:,.0f} | Median: {median:,.0f}")
    print(f"Saved charts to {OUT.relative_to(BASE)}/")


if __name__ == "__main__":
    main()
