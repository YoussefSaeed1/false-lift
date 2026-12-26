"""Draw docs/h0_h1.svg from results/test_curves.csv."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
NAMES = {"before_after": "Before/after", "matched_did": "Matched branches"}
W, LEFT, STEP, SCALE = 760, 40, 22.6, 0.62


def outline(d, base, start=0):
    """Outline of the bins, from bin number `start` to the last one."""
    path, x = f"M{LEFT + start * STEP:.1f} {base}", LEFT + start * STEP
    for n in d["pilots"].iloc[start:]:
        x += STEP
        path += f"V{base - n * SCALE:.1f}H{x:.1f}"
    return path + f"V{base}"


def chart(c, ink="#1F2428", soft="#57606A", grey="#6E7781", teal="#0F7B6C", coral="#D1472C", bg="#FFFFFF"):
    text = lambda x, y, s, size=15, fill=ink, extra="": f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{s}</text>'
    cut_bin = 12                                     # the cut-off is the edge where bin 12 starts
    cut_x = LEFT + cut_bin * STEP
    out = []
    for m, base in (("before_after", 230), ("matched_did", 450)):
        h0, h1 = (c[(c["method"] == m) & (c["effect"] == e)].reset_index(drop=True) for e in (0.0, 0.1))
        assert abs(h0["from_t"][cut_bin] - 2.262157) < 1e-5
        false_lift, found = (d["pilots"].iloc[cut_bin:].sum() / 10 for d in (h0, h1))
        out += [
            f'<path d="{outline(h1, base, cut_bin)}Z" fill="{teal}" fill-opacity=".18"/>',
            f'<path d="{outline(h0, base, cut_bin)}Z" fill="{coral}" fill-opacity=".8"/>',
            f'<path d="{outline(h0, base)}" fill="none" stroke="{grey}" stroke-width="2"/>',
            f'<path d="{outline(h1, base)}" fill="none" stroke="{teal}" stroke-width="2"/>',
            f'<line x1="{LEFT}" x2="{LEFT + 30 * STEP}" y1="{base}" y2="{base}" stroke="{grey}"/>',
            text(500, base - 130, NAMES[m], 18, ink, 'font-weight="600"'),
            text(500, base - 104, f"False lift: {false_lift:.1f}%"),
            text(500, base - 80, f"+10% found: {found:.1f}%"),
        ]
    out += [
        f'<line x1="{cut_x:.1f}" x2="{cut_x:.1f}" y1="44" y2="458" stroke="{soft}" stroke-width="1.5" stroke-dasharray="6 4"/>',
        text(f"{cut_x + 8:.1f}", 34, "Past this line, the pilot says &#8220;it worked&#8221;", 14, soft),
    ]
    for x, color, label in ((40, grey, "H0: nothing changed"), (270, teal, "H1: +10% added by us"), (510, coral, "False lift")):
        out += [f'<rect x="{x}" y="480" width="13" height="13" rx="2" fill="{color}"/>', text(x + 20, 491, label, 14, soft)]
    out.append(text(40, 520, "1,000 pilots per curve, 10 random branches each, 2018 to 2019. Horizontal: t statistic. Height: number of pilots.", 13, soft))
    title = "Before/after says it worked far more often than matched branches when nothing changed"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 540" font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img">'
            f'<title>{title}</title><rect width="{W}" height="540" fill="{bg}"/>' + "".join(out) + "</svg>\n")


if __name__ == "__main__":
    curves = pd.read_csv(ROOT / "results" / "test_curves.csv")
    (ROOT / "docs" / "h0_h1.svg").write_text(chart(curves), encoding="utf-8")
