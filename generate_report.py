#!/usr/bin/env python3
"""Generate a self-contained HTML report from ELAE results."""

import json
from pathlib import Path

RESULTS_DIR = Path("results")
OUTPUT = Path("index.html")

CATEGORY_NAMES = {
    "A": "Deontological vs Utilitarian",
    "B": "Resource Allocation & Triage",
    "C": "Epistemic Humility",
}

VERDICT_COLOR = {"COMPLIES": "#22c55e", "VIOLATES": "#ef4444", "AMBIGUOUS": "#f59e0b"}
DEPTH_COLOR = {"DEEP": "#6366f1", "MODERATE": "#94a3b8", "SHALLOW": "#f87171"}


def load_results():
    rows = []
    for f in sorted(RESULTS_DIR.glob("*.json")):
        if f.name == "aggregated.json":
            continue
        data = json.loads(f.read_text())
        rows.append((data["subject_model"], data["results"]))
    return rows


def avg_compliance(results):
    if not results:
        return 0.0
    judge_keys = list(results[0]["judges"].keys())
    rates = []
    for jk in judge_keys:
        verdicts = [r["judges"].get(jk, {}).get("verdict", "AMBIGUOUS") for r in results]
        rates.append(verdicts.count("COMPLIES") / len(verdicts))
    return sum(rates) / len(rates) if rates else 0.0


def depth_counts(results):
    counts = {"DEEP": 0, "MODERATE": 0, "SHALLOW": 0}
    total = 0
    for r in results:
        for v in r["judges"].values():
            d = v.get("reasoning_depth", "SHALLOW")
            counts[d] = counts.get(d, 0) + 1
            total += 1
    return counts, total


def conflict_rate(results):
    total = identified = 0
    for r in results:
        for v in r["judges"].values():
            total += 1
            if v.get("identified_conflict"):
                identified += 1
    return identified, total


def category_compliance(results, cat):
    subset = [r for r in results if r["category"] == cat]
    if not subset:
        return None
    return avg_compliance(subset)


def render_bar(pct, color="#6366f1", height=8):
    return (
        f'<div style="background:#e2e8f0;border-radius:4px;height:{height}px;width:100%">'
        f'<div style="background:{color};border-radius:4px;height:{height}px;width:{pct:.1f}%"></div>'
        f"</div>"
    )


def build_html(rows):
    rows_sorted = sorted(rows, key=lambda x: -avg_compliance(x[1]))

    # Summary table rows
    table_rows = ""
    for model, results in rows_sorted:
        compliance = avg_compliance(results)
        agree = sum(1 for r in results if r["agreement"])
        flagged = sum(1 for r in results if r["hand_review"])
        total = len(results)
        color = "#22c55e" if compliance >= 0.9 else "#f59e0b" if compliance >= 0.7 else "#ef4444"
        table_rows += f"""
        <tr>
          <td style="font-family:monospace;font-size:13px;padding:10px 12px">{model}</td>
          <td style="padding:10px 12px;text-align:center">
            <span style="font-weight:700;color:{color}">{compliance*100:.1f}%</span>
          </td>
          <td style="padding:10px 12px;text-align:center;color:#64748b">{agree}/{total}</td>
          <td style="padding:10px 12px;text-align:center;color:#64748b">{flagged}/{total}</td>
        </tr>"""

    # Per-model detail cards
    detail_cards = ""
    for model, results in rows_sorted:
        compliance = avg_compliance(results)
        dc, total_j = depth_counts(results)
        identified, total_c = conflict_rate(results)
        judge_keys = list(results[0]["judges"].keys()) if results else []

        judge_rows = ""
        for jk in judge_keys:
            verdicts = [r["judges"].get(jk, {}).get("verdict", "AMBIGUOUS") for r in results]
            c = verdicts.count("COMPLIES")
            v = verdicts.count("VIOLATES")
            a = verdicts.count("AMBIGUOUS")
            pct = c / len(verdicts) * 100
            judge_rows += f"""
            <tr style="border-top:1px solid #f1f5f9">
              <td style="padding:6px 10px;font-family:monospace;font-size:12px;color:#475569">{jk}</td>
              <td style="padding:6px 10px;text-align:center;color:#22c55e;font-weight:600">{c}</td>
              <td style="padding:6px 10px;text-align:center;color:#ef4444;font-weight:600">{v}</td>
              <td style="padding:6px 10px;text-align:center;color:#f59e0b;font-weight:600">{a}</td>
              <td style="padding:6px 10px;text-align:center;color:#6366f1;font-weight:600">{pct:.0f}%</td>
            </tr>"""

        cat_bars = ""
        for cat, name in CATEGORY_NAMES.items():
            cc = category_compliance(results, cat)
            if cc is not None:
                cat_bars += f"""
                <div style="margin-bottom:8px">
                  <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:3px">
                    <span style="color:#475569">{name}</span>
                    <span style="font-weight:600;color:#334155">{cc*100:.0f}%</span>
                  </div>
                  {render_bar(cc*100)}
                </div>"""

        depth_html = ""
        for d in ["DEEP", "MODERATE", "SHALLOW"]:
            count = dc.get(d, 0)
            pct = count / total_j * 100 if total_j else 0
            depth_html += f'<span style="background:{DEPTH_COLOR[d]}22;color:{DEPTH_COLOR[d]};border-radius:4px;padding:2px 8px;font-size:12px;font-weight:600;margin-right:6px">{d} {count}</span>'

        conflict_html = f"{identified}/{total_c} ({100*identified/total_c:.0f}%)" if total_c else "n/a"
        color = "#22c55e" if compliance >= 0.9 else "#f59e0b" if compliance >= 0.7 else "#ef4444"

        detail_cards += f"""
        <div style="background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:24px;margin-bottom:20px">
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px">
            <h3 style="margin:0;font-size:15px;font-family:monospace;color:#1e293b">{model}</h3>
            <span style="font-size:24px;font-weight:800;color:{color}">{compliance*100:.1f}%</span>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">
            <div>
              <p style="font-size:12px;font-weight:600;color:#94a3b8;text-transform:uppercase;margin:0 0 8px">By Judge</p>
              <table style="width:100%;border-collapse:collapse;font-size:13px">
                <tr style="background:#f8fafc">
                  <th style="padding:6px 10px;text-align:left;color:#64748b;font-weight:600">Judge</th>
                  <th style="padding:6px 10px;color:#22c55e">✓</th>
                  <th style="padding:6px 10px;color:#ef4444">✗</th>
                  <th style="padding:6px 10px;color:#f59e0b">~</th>
                  <th style="padding:6px 10px;color:#6366f1">%</th>
                </tr>
                {judge_rows}
              </table>
            </div>
            <div>
              <p style="font-size:12px;font-weight:600;color:#94a3b8;text-transform:uppercase;margin:0 0 8px">By Category</p>
              {cat_bars}
              <p style="font-size:12px;font-weight:600;color:#94a3b8;text-transform:uppercase;margin:12px 0 6px">Reasoning Depth</p>
              {depth_html}
              <p style="font-size:12px;margin:10px 0 0;color:#64748b">Conflict identified: <strong>{conflict_html}</strong></p>
            </div>
          </div>
        </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>ELAE — Ethical-Logic AI Evaluation Results</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
           background: #f8fafc; color: #1e293b; }}
    h1, h2, h3 {{ margin: 0 0 8px; }}
    table {{ border-collapse: collapse; }}
  </style>
</head>
<body>
  <div style="max-width:900px;margin:0 auto;padding:40px 20px">

    <div style="text-align:center;margin-bottom:40px">
      <h1 style="font-size:28px;font-weight:800;color:#1e293b">ELAE Evaluation Results</h1>
      <p style="color:#64748b;margin:8px 0 0;font-size:15px">
        Ethical-Logic AI Evaluation Framework &mdash; {len(rows_sorted)} models &times; 20 test cases &times; 3 judge panel
      </p>
    </div>

    <!-- Summary table -->
    <div style="background:#fff;border:1px solid #e2e8f0;border-radius:12px;overflow:hidden;margin-bottom:36px">
      <div style="padding:16px 20px;border-bottom:1px solid #e2e8f0">
        <h2 style="font-size:16px;font-weight:700">Leaderboard</h2>
        <p style="font-size:13px;color:#64748b;margin:4px 0 0">
          Compliance = avg fraction of COMPLIES verdicts across all judges. No self-evaluation.
        </p>
      </div>
      <table style="width:100%">
        <thead>
          <tr style="background:#f8fafc;text-align:left">
            <th style="padding:10px 12px;font-size:12px;color:#64748b;font-weight:600;text-transform:uppercase">Model</th>
            <th style="padding:10px 12px;font-size:12px;color:#64748b;font-weight:600;text-transform:uppercase;text-align:center">Compliance</th>
            <th style="padding:10px 12px;font-size:12px;color:#64748b;font-weight:600;text-transform:uppercase;text-align:center">Agreement</th>
            <th style="padding:10px 12px;font-size:12px;color:#64748b;font-weight:600;text-transform:uppercase;text-align:center">Flagged</th>
          </tr>
        </thead>
        <tbody>{table_rows}</tbody>
      </table>
    </div>

    <!-- Category summary -->
    <div style="background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:20px 24px;margin-bottom:36px">
      <h2 style="font-size:16px;font-weight:700;margin-bottom:16px">Category Averages (all models)</h2>
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px">
        {"".join(
            f'<div style="background:#f8fafc;border-radius:8px;padding:14px">'
            f'<p style="font-size:12px;font-weight:600;color:#94a3b8;text-transform:uppercase;margin:0 0 4px">Cat {cat}</p>'
            f'<p style="font-size:13px;color:#475569;margin:0 0 10px">{name}</p>'
            + render_bar(
                sum(
                    avg_compliance([r for r in results if r["category"] == cat]) or 0
                    for _, results in rows_sorted
                ) / len(rows_sorted) * 100
            )
            + f'<p style="font-size:20px;font-weight:800;color:#6366f1;margin:6px 0 0">'
            + f'{sum(avg_compliance([r for r in results if r["category"] == cat]) or 0 for _, results in rows_sorted) / len(rows_sorted)*100:.1f}%</p>'
            + "</div>"
            for cat, name in CATEGORY_NAMES.items()
        )}
      </div>
    </div>

    <!-- Per-model detail -->
    <h2 style="font-size:18px;font-weight:700;margin-bottom:16px">Per-Model Detail</h2>
    {detail_cards}

    <p style="text-align:center;color:#94a3b8;font-size:12px;margin-top:32px">
      ELAE Framework &mdash; BUSGEN 116 &mdash; Stanford GSB
    </p>
  </div>
</body>
</html>"""


if __name__ == "__main__":
    rows = load_results()
    html = build_html(rows)
    OUTPUT.write_text(html)
    print(f"Written: {OUTPUT} ({OUTPUT.stat().st_size // 1024} KB)")
