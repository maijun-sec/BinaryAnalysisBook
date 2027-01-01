# -*- coding: utf-8 -*-
"""svgkit - 零依赖的 SVG 技术图示生成工具（用于《二进制分析与 Pwn 入门》）。

用法示例:
    from svgkit import Canvas, C
    c = Canvas(900, 480, title="示例")
    c.box(60, 60, 200, 70, "源代码", fill=C["bluebg"], stroke=C["blue"])
    c.arrow(280, 95, 420, 95, "gcc")
    c.save("book/images/demo.svg")
"""
import os
import xml.etree.ElementTree as ET

FONT = "'Segoe UI','Microsoft YaHei','Noto Sans CJK SC','PingFang SC',sans-serif"
MONO = "'Cascadia Mono','Consolas','DejaVu Sans Mono','Courier New',monospace"

C = {
    "ink": "#0f172a",
    "muted": "#64748b",
    "line": "#94a3b8",
    "panel": "#f8fafc",
    "blue": "#2563eb",
    "bluebg": "#dbeafe",
    "green": "#047857",
    "greenbg": "#d1fae5",
    "amber": "#b45309",
    "amberbg": "#fef3c7",
    "red": "#dc2626",
    "redbg": "#fee2e2",
    "purple": "#6d28d9",
    "purplebg": "#ede9fe",
    "pink": "#be185d",
    "pinkbg": "#fce7f3",
    "teal": "#0f766e",
    "tealbg": "#ccfbf1",
    "slate": "#334155",
    "slatebg": "#e2e8f0",
    "codebg": "#0f172a",
    "codetx": "#e2e8f0",
}

_MARKERS = {
    C["line"]: "ar",
    C["slate"]: "ars",
    C["blue"]: "arb",
    C["green"]: "arg",
    C["amber"]: "ara",
    C["red"]: "arr",
    C["purple"]: "arp",
    C["pink"]: "ark",
    C["teal"]: "art",
    C["ink"]: "ari",
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Canvas(object):
    def __init__(self, w, h, title="", bg="#ffffff"):
        self.w = w
        self.h = h
        self.doc_title = title
        self.bg = bg
        self.p = []

    # ---------- 底层 ----------
    def add(self, s):
        self.p.append(s)

    def _defs(self):
        out = ['<defs>']
        for col, mid in _MARKERS.items():
            out.append(
                '<marker id="%s" viewBox="0 0 10 10" refX="9" refY="5" '
                'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
                '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>' % (mid, col)
            )
        out.append(
            '<marker id="dot" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" '
            'markerHeight="6"><circle cx="5" cy="5" r="4" fill="%s"/></marker>' % C["ink"]
        )
        out.append("</defs>")
        return "".join(out)

    # ---------- 图元 ----------
    def rect(self, x, y, w, h, fill="none", stroke=None, rx=8, sw=1.6, dash=None, op=1.0):
        st = stroke if stroke else "none"
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.add(
            '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" stroke="%s" '
            'stroke-width="%g" opacity="%g"%s/>' % (x, y, w, h, rx, fill, st, sw, op, d)
        )

    def circle(self, cx, cy, r, fill="none", stroke=None, sw=1.6, dash=None):
        st = stroke if stroke else "none"
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.add(
            '<circle cx="%g" cy="%g" r="%g" fill="%s" stroke="%s" stroke-width="%g"%s/>'
            % (cx, cy, r, fill, st, sw, d)
        )

    def text(self, x, y, s, size=14, fill=None, anchor="middle", weight="400",
             family=None, style="normal", rotate=None, opacity=1.0):
        fill = fill if fill else C["ink"]
        family = family if family else FONT
        tr = ' transform="rotate(%g %g %g)"' % (rotate, x, y) if rotate is not None else ""
        spans = []
        for i, ln in enumerate(str(s).split("\n")):
            dy = 0 if i == 0 else size * 1.35
            spans.append('<tspan x="%g" dy="%g">%s</tspan>' % (x, dy, esc(ln)))
        self.add(
            '<text x="%g" y="%g" font-family="%s" font-size="%g" fill="%s" text-anchor="%s" '
            'font-weight="%s" font-style="%s" opacity="%g"%s>%s</text>'
            % (x, y, family, size, fill, anchor, weight, style, opacity, tr, "".join(spans))
        )

    def mono(self, x, y, s, size=12.5, fill=None, anchor="start", weight="400"):
        self.text(x, y, s, size=size, fill=fill, anchor=anchor, weight=weight, family=MONO)

    def line(self, x1, y1, x2, y2, stroke=None, sw=1.5, dash=None, marker=False):
        st = stroke if stroke else C["line"]
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        m = ""
        if marker:
            m = ' marker-end="url(#%s)"' % _MARKERS.get(st, "ar")
        self.add(
            '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g" '
            'stroke-linecap="round"%s%s/>' % (x1, y1, x2, y2, st, sw, d, m)
        )

    def path(self, d, stroke=None, sw=1.6, fill="none", dash=None, marker=False):
        st = stroke if stroke else C["line"]
        ds = ' stroke-dasharray="%s"' % dash if dash else ""
        m = ' marker-end="url(#%s)"' % _MARKERS.get(st, "ar") if marker else ""
        self.add(
            '<path d="%s" fill="%s" stroke="%s" stroke-width="%g" stroke-linecap="round"%s%s/>'
            % (d, fill, st, sw, ds, m)
        )

    def arrow(self, x1, y1, x2, y2, label=None, color=None, sw=1.8, dash=None,
              lsize=12, loff=0, ldy=-7):
        st = color if color else C["slate"]
        self.line(x1, y1, x2, y2, stroke=st, sw=sw, dash=dash, marker=True)
        if label:
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2 + ldy
            if loff:
                mx += loff
            self.text(mx, my, label, size=lsize, fill=st, anchor="middle", weight="600")

    def elbow(self, pts, label=None, color=None, sw=1.8, dash=None, lsize=12):
        """折线箭头: pts=[(x,y), ...]"""
        st = color if color else C["slate"]
        d = "M " + " L ".join("%g %g" % p for p in pts)
        self.path(d, stroke=st, sw=sw, dash=dash, marker=True)
        if label:
            self.text(pts[0][0], pts[0][1] - 8, label, size=lsize, fill=st, anchor="middle", weight="600")

    # ---------- 复合元素 ----------
    def box(self, x, y, w, h, label, sub=None, fill="#ffffff", stroke=None,
            size=14, radius=8, tcolor=None, weight="600", family=None, sw=1.6,
            sub_size=11.5, sub_color=None, dash=None, anchor="middle"):
        self.rect(x, y, w, h, fill=fill, stroke=stroke, rx=radius, sw=sw, dash=dash)
        tcolor = tcolor if tcolor else C["ink"]
        if sub:
            self.text(x + w / 2, y + h / 2 - 2, label, size=size, fill=tcolor,
                      weight=weight, family=family)
            self.text(x + w / 2, y + h / 2 + size + 4, sub, size=sub_size,
                      fill=sub_color if sub_color else C["muted"], family=family or FONT)
        else:
            self.text(x + w / 2, y + h / 2 + size * 0.35, label, size=size, fill=tcolor,
                      weight=weight, family=family)

    def panel(self, x, y, w, h, title=None, fill="none", stroke=None, dash="6 4",
              sw=1.4, tsize=13, radius=10, tcolor=None):
        self.rect(x, y, w, h, fill=fill, stroke=stroke if stroke else C["line"],
                  rx=radius, sw=sw, dash=dash)
        if title:
            self.text(x + 12, y + 20, title, size=tsize, anchor="start",
                      fill=tcolor if tcolor else C["muted"], weight="700")

    def chip(self, x, y, w, h, label, fill="#ffffff", stroke=None, size=12,
             family=None, tcolor=None, radius=6, weight="600"):
        self.rect(x, y, w, h, fill=fill, stroke=stroke, rx=radius, sw=1.4)
        self.text(x + w / 2, y + h / 2 + size * 0.35, label, size=size,
                  fill=tcolor if tcolor else C["ink"], weight=weight, family=family)

    def label(self, x, y, s, size=12.5, fill=None, anchor="start", weight="600"):
        self.text(x, y, s, size=size, fill=fill if fill else C["ink"], anchor=anchor,
                  weight=weight)

    def caption(self, x, y, s, size=11.5, fill=None, anchor="middle"):
        self.text(x, y, s, size=size, fill=fill if fill else C["muted"], anchor=anchor)

    def title(self, s, y=30, size=17, fill=None):
        self.text(self.w / 2, y, s, size=size, fill=fill if fill else C["ink"],
                  weight="700", anchor="middle")

    def codeblock(self, x, y, w, lines, size=12, pad=10, lh=17, fill="#0f172a",
                  tcolor="#e2e8f0", title=None, title_fill="#0f172a"):
        h = pad * 2 + lh * len(lines) + (22 if title else 0)
        self.rect(x, y, w, h, fill=fill, rx=8, stroke="#1e293b", sw=1.2)
        cy = y + pad + 14
        if title:
            self.rect(x, y, w, 26, fill="#1e293b", rx=8, stroke="none")
            self.rect(x, y + 18, w, 8, fill="#1e293b", stroke="none")
            self.mono(x + 12, y + 18, title, size=11.5, fill="#94a3b8")
            cy = y + 26 + pad + 8
        for ln in lines:
            self.mono(x + pad, cy, ln, size=size, fill=tcolor)
            cy += lh
        return h

    def table(self, x, y, w, col_w, rows, head=None, size=12, lh=20, rowh=26,
              head_fill="#e2e8f0", stroke="#cbd5e1", mono_cols=(), align=None):
        """rows: list of list[str]; col_w: list of widths summing to w."""
        if not align or len(align) != len(col_w):
            align = ["start"] * len(col_w)
        cy = y
        if head:
            self.rect(x, cy, w, rowh, fill=head_fill, rx=0, stroke=stroke, sw=1)
            cx = x
            for i, ctxt in enumerate(head):
                if align[i] == "middle":
                    self.text(cx + col_w[i] / 2, cy + rowh * 0.68, ctxt, size=size,
                              anchor="middle", weight="700")
                else:
                    self.text(cx + 8, cy + rowh * 0.68, ctxt, size=size, anchor="start",
                              weight="700")
                cx += col_w[i]
            cy += rowh
        for r in rows:
            self.rect(x, cy, w, rowh, fill="#ffffff", stroke=stroke, sw=1)
            cx = x
            for i, cell in enumerate(r):
                fam = MONO if i in mono_cols else FONT
                fill = C["ink"]
                txt = str(cell)
                if txt.startswith("!"):
                    txt = txt[1:]
                    fill = C["red"]
                elif txt.startswith("@"):
                    txt = txt[1:]
                    fill = C["green"]
                if align[i] == "middle":
                    self.text(cx + col_w[i] / 2, cy + rowh * 0.68, txt, size=size,
                              anchor="middle", family=fam, fill=fill)
                else:
                    self.text(cx + 8, cy + rowh * 0.68, txt, size=size, anchor="start",
                              family=fam, fill=fill)
                cx += col_w[i]
            cy += rowh
        return cy - y

    def bullet(self, x, y, s, size=12.5, color=None, bullet_color=None, dy=18):
        self.circle(x + 3.5, y - 4, 3, fill=bullet_color or C["blue"])
        self.text(x + 14, y, s, size=size, anchor="start", fill=color or C["ink"])
        return dy

    def note(self, x, y, w, text_lines, kind="info", size=12):
        pal = {
            "info": (C["bluebg"], C["blue"]),
            "warn": (C["amberbg"], C["amber"]),
            "danger": (C["redbg"], C["red"]),
            "ok": (C["greenbg"], C["green"]),
        }
        bg, fg = pal[kind]
        h = 16 + 18 * len(text_lines)
        self.rect(x, y, w, h, fill=bg, rx=8, stroke=fg, sw=1.2)
        cy = y + 22
        for ln in text_lines:
            self.text(x + 12, cy, ln, size=size, anchor="start", fill=C["ink"])
            cy += 18
        return h

    # ---------- 输出 ----------
    def dump(self):
        head = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" '
            'viewBox="0 0 %g %g" font-family="%s">\n' % (self.w, self.h, self.w, self.h, FONT)
        )
        t = ""
        if self.doc_title:
            t = '<title>%s</title>\n' % esc(self.doc_title)
        body = self._defs() + "\n" + t + '<rect width="%g" height="%g" fill="%s"/>\n' % (
            self.w, self.h, self.bg)
        body += "\n".join(self.p) + "\n</svg>\n"
        return head + body

    def save(self, path):
        d = os.path.dirname(path)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        data = self.dump()
        ET.fromstring(data.split("\n", 1)[1])  # 校验 XML 合法性
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(data)
        return path
