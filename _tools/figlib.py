import cairosvg, html, sys
FONT = "Inter, Arial, sans-serif"
class S:
    def __init__(s, W, H, bg="#ffffff"):
        s.W, s.H, s.o = W, H, []
        s.o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
        s.o.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#64748b"/></marker></defs>')
        s.rect(0, 0, W, H, bg, "none", 0, 0)
    def t(s, x, y, txt, size=16, w=400, fill="#1e293b", anchor="start"):
        s.o.append(f'<text xml:space="preserve" x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{html.escape(txt)}</text>')
    def rect(s, x, y, w, h, fill="#fff", stroke="#cbd5e1", sw=1.5, rx=12):
        s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def arrow(s, d, dash=False, col="#64748b"):
        da = ' stroke-dasharray="8 6"' if dash else ''
        s.o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2.5"{da} marker-end="url(#ah)"/>')
    def circ(s, x, y, r, fill):
        s.o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')
    def save(s, base):
        s.o.append('</svg>'); svg = "\n".join(s.o)
        open(base + ".svg", "w").write(svg)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=base + ".png", output_width=s.W*2)

BLUE, BLUE_L = "#2563eb", "#eff6ff"
TEAL, TEAL_L = "#0d9488", "#f0fdfa"
AMB, AMB_L = "#d97706", "#fffbeb"
VIO, VIO_L = "#7c3aed", "#f5f3ff"
GRN, GRN_L = "#059669", "#ecfdf5"
SLT, SLT_L = "#475569", "#f1f5f9"

RED, RED_L = "#dc2626", "#fef2f2"
