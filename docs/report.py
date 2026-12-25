"""Generate the GitHub figure from complaint shares in the SQLite view."""
import sqlite3
from contextlib import closing
from src.dataset import DATABASE
from html import escape
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with closing(sqlite3.connect(DATABASE, uri=True)) as db:
    db.row_factory = sqlite3.Row
    rows = db.execute("SELECT * FROM topic_gap").fetchall()
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="425" viewBox="0 0 1100 425">
<title>Five largest differences in low-rated review topics</title>
<rect width="1100" height="425" fill="#191933" rx="16"/>
<g font-family="Arial, sans-serif" fill="white">
<text x="38" y="48" font-size="25" font-weight="bold">Where did the two review samples differ most?</text>
<text x="38" y="78" font-size="16" fill="#CCD1E3">Share of one- and two-star reviews mentioning each topic, 11 May to 26 July 2026</text>
<circle cx="262" cy="118" r="7" fill="#63E5BA"/><text x="278" y="124" font-size="16">Blinkit · 331 low ratings</text>
<circle cx="513" cy="118" r="7" fill="#BAA6FF"/><text x="529" y="124" font-size="16">Zepto · 3,738 low ratings</text>
<text x="1046" y="124" text-anchor="end" font-size="16">Blinkit minus Zepto</text>''']
for n, row in enumerate(rows[:5]):
    y = 161 + 49*n
    a, b = (float(row[key])*100 for key in ("blinkit","zepto"))
    xa, xb = 254 + 12*a, 254 + 12*b
    svg.append(f"""<text x="38" y="{y+6}" font-size="18">{escape(row['topic'])}</text>
<path d="M254 {y}H854" stroke="#394056"/>
<path d="M{xa:.2f} {y}H{xb:.2f}" stroke="#9295AB" stroke-width="3"/>
<text x="1046" y="{y+6}" text-anchor="end" font-size="18">{a-b:+.1f} pp</text>""")
    for x, value, color, other in [(xa,a,"#63E5BA",xb),(xb,b,"#BAA6FF",xa)]:
        shift, align = (13,"start") if x > other else (-13,"end")
        svg.append(f'<circle cx="{x:.2f}" cy="{y}" r="7" fill="{color}"/>')
        svg.append(f'<text x="{x+shift:.2f}" y="{y+5}" font-size="15" fill="{color}" text-anchor="{align}">{value:.1f}%</text>')
svg.append('<text x="38" y="402" font-size="15" fill="#CCD1E3">One review can mention several issues. The five largest gaps are ranked by absolute percentage-point difference.</text></g></svg>')
(root/"docs/complaints.svg").write_text("\n".join(svg), encoding="utf8")
