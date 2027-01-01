#!/usr/bin/env python3
"""Generate the light/dark animated SVG figures for posts/articles/lease-fencing-token.mdx.

Usage: python3 images/posts/_src/lease-fencing/gen.py
Palette mirrors the --seh-* variables in style.css. Animation is CSS inside the SVG
and is disabled under prefers-reduced-motion (the final state is then shown).
"""
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "lease-fencing"

LIGHT = dict(surface="#ffffff", surface2="#f4f3ef", ink="#24221d", muted="#6f6a5e",
             line="#e4e1d8", line2="#d4d0c3", accent="#9a4a1f", accent_soft="#f8ede3",
             blue="#1f5f8b", blue_soft="#e9f1f7", green="#1e7a4c", green_soft="#e9f4ec",
             plum="#6d4a8a", badge_ink="#ffffff")
DARK = dict(surface="#1e1c19", surface2="#242220", ink="#ece7db", muted="#a89f8d",
            line="#33302a", line2="#423e35", accent="#d9905f", accent_soft="#2e2118",
            blue="#7db3d9", blue_soft="#1b2836", green="#6fc491", green_soft="#182a20",
            plum="#bb9ad9", badge_ink="#1e1c19")

FONT = "'PingFang SC', 'Noto Sans SC', 'Microsoft YaHei', 'WenQuanYi Micro Hei', sans-serif"


class Fig:
    def __init__(self, w, h, label, duration, c):
        self.w, self.h, self.label, self.dur, self.c = w, h, label, duration, c
        self.body = []
        self.steps = {}  # step index -> percent at which it appears

    def step(self, i, pct):
        self.steps[i] = pct
        return f'class="st st{i}"'

    def add(self, s):
        self.body.append(s)

    def css(self):
        out = [f".st{{animation-duration:{self.dur}s;animation-iteration-count:infinite;animation-timing-function:ease-out}}"]
        for i, p in sorted(self.steps.items()):
            if p == 0:
                kf = "0%,92%{opacity:1}97%,100%{opacity:0}"
            else:
                kf = f"0%,{p}%{{opacity:0}}{p + 2}%,92%{{opacity:1}}97%,100%{{opacity:0}}"
            out.append(f"@keyframes k{i}{{{kf}}}.st{i}{{animation-name:k{i}}}")
        out.append("@media (prefers-reduced-motion:reduce){.st,.mv{animation:none!important;opacity:1!important;transform:none!important}}")
        return "".join(out)

    def render(self, extra_css=""):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'role="img" aria-label="{self.label}" style="font-family:{FONT}">\n'
                f'<style>{self.css()}{extra_css}</style>\n' + "\n".join(self.body) + "\n</svg>\n")


def text(x, y, s, c, size=12.5, fill=None, weight=None, anchor="start", extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill or c["ink"]}" '
            f'text-anchor="{anchor}"{w}{extra}>{s}</text>')


def badge(x, y, n, c, color):
    return (f'<circle cx="{x}" cy="{y}" r="9" fill="{color}"/>'
            f'<text x="{x}" y="{y + 4.2}" font-size="11.5" font-weight="700" fill="{c["badge_ink"]}" text-anchor="middle">{n}</text>')


def arrow(x1, y1, x2, y2, color, width=2, dashed=False):
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    L, Wd = 9, 4.5
    bx, by = x2 - L * math.cos(ang), y2 - L * math.sin(ang)
    px, py = -math.sin(ang) * Wd, math.cos(ang) * Wd
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{width}"{dash}/>'
            f'<polygon points="{x2},{y2} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" fill="{color}"/>')


def cross(x, y, color, r=7):
    return (f'<path d="M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}" '
            f'stroke="{color}" stroke-width="3" stroke-linecap="round"/>')


def hatch_defs(c):
    return (f'<defs><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="8" height="8" fill="{c["surface2"]}"/><rect width="3" height="8" fill="{c["line2"]}" opacity="0.55"/></pattern></defs>')


# ---------------------------------------------------------------- figure 1
def fig_timeline(c):
    f = Fig(720, 372, "时序图：worker A 持有租约后停顿，租约过期，worker B 接管并写入新状态，A 醒来后把旧状态写回去，覆盖了新状态", 16, c)
    f.add(hatch_defs(c))
    lanes = [(56, "调度器", "发放租约"), (140, "Worker A", "旧执行者"), (236, "存储", "run 的会话状态"), (326, "Worker B", "新执行者")]
    for y, a, b in lanes:
        f.add(f'<rect x="8" y="{y - 30}" width="704" height="60" rx="10" fill="{c["surface2"]}"/>')
        f.add(text(20, y - 2, a, c, 13.5, weight=700))
        f.add(text(20, y + 15, b, c, 11, fill=c["muted"]))

    def bar(x1, x2, y, fill, stroke, n, label, color, dashed=False, pattern=False, cls=""):
        d = ' stroke-dasharray="5 4"' if dashed else ""
        fl = "url(#hatch)" if pattern else fill
        s = f'<g {cls}><rect x="{x1}" y="{y - 13}" width="{x2 - x1}" height="26" rx="6" fill="{fl}" stroke="{stroke}"{d}/>'
        tx = x1 + 10
        if n:
            s += badge(x1 + 15, y, n, c, color)
            tx = x1 + 30
        if pattern:
            s += f'<rect x="{tx - 5}" y="{y - 9}" width="{len(label) * 12 + 6}" height="18" rx="4" fill="{c["surface"]}"/>'
        s += text(tx, y + 4.5, label, c, 12, fill=c["ink"]) + "</g>"
        return s

    # expiry marker
    f.add(f'<g {f.step(3, 26)}><line x1="330" y1="24" x2="330" y2="356" stroke="{c["accent"]}" stroke-width="1.6" stroke-dasharray="5 4"/>'
          + badge(330, 12, 3, c, c["accent"]) + text(344, 16.5, "租约过期", c, 12, fill=c["accent"], weight=700) + "</g>")

    f.add(bar(150, 330, 56, c["accent_soft"], c["accent"], 1, "租约 → A（有期限）", c["accent"], cls=f.step(0, 0)))
    f.add(bar(345, 700, 56, c["blue_soft"], c["blue"], None, "租约 → B（更晚的一份）", c["blue"], cls=f.step(4, 40)))
    f.add(bar(150, 250, 140, c["accent_soft"], c["accent"], None, "执行中", c["accent"], cls=f.step(0, 0)))
    f.add(bar(250, 500, 140, None, c["accent"], 2, "停顿：GC / 缺页 / 被抢占", c["accent"], dashed=True, pattern=True, cls=f.step(1, 12)))
    f.add(bar(500, 700, 140, c["accent_soft"], c["accent"], None, "醒来，仍自认持有租约", c["accent"], cls=f.step(6, 70)))
    f.add(bar(345, 600, 326, c["blue_soft"], c["blue"], 4, "接管：从检查点恢复，继续执行", c["blue"], cls=f.step(4, 40)))

    def seg(x1, x2, fill, stroke, l1, l2=None, color=None):
        s = f'<rect x="{x1}" y="214" width="{x2 - x1}" height="44" rx="6" fill="{fill}" stroke="{stroke}"/>'
        if l2:
            s += text((x1 + x2) / 2, 232, l1, c, 12, anchor="middle", weight=700, fill=color or c["ink"])
            s += text((x1 + x2) / 2, 248, l2, c, 11, anchor="middle", fill=c["muted"])
        else:
            s += text((x1 + x2) / 2, 240, l1, c, 12, anchor="middle", weight=700, fill=color or c["ink"])
        return s

    f.add(f'<g {f.step(0, 0)}>' + seg(150, 470, c["surface"], c["line2"], "state = v1", "A 写回的检查点") + "</g>")
    f.add(f'<g {f.step(5, 55)}>' + seg(470, 560, c["green_soft"], c["green"], "B 的新状态", None, c["green"]) + "</g>")
    f.add(f'<g {f.step(6, 70)}>' + seg(560, 700, c["accent_soft"], c["accent"], "旧状态覆盖了新状态", None, c["accent"]) + "</g>")

    f.add(f'<g {f.step(5, 55)}>' + arrow(470, 313, 470, 260, c["green"], 2.4) + badge(470, 289, 5, c, c["green"])
          + text(484, 293, "B 写入新状态", c, 12, fill=c["green"], weight=700) + "</g>")
    f.add(f'<g {f.step(6, 70)}>' + arrow(560, 153, 560, 212, c["accent"], 2.4) + badge(560, 182, 6, c, c["accent"])
          + text(574, 186, "迟到的旧写入", c, 12, fill=c["accent"], weight=700) + "</g>")
    return f.render()


# ---------------------------------------------------------------- figure 2
def fig_gap(c):
    f = Fig(720, 230, "示意图：A 检查租约有效之后、写入发出之前，停顿期间租约过期，B 接手并写入，检查的结论已经过时", 12, c)
    f.add(hatch_defs(c))
    y = 118
    f.add(f'<g {f.step(0, 0)}><line x1="30" y1="{y}" x2="690" y2="{y}" stroke="{c["line2"]}" stroke-width="2"/>'
          + text(690, y + 22, "时间", c, 11.5, fill=c["muted"], anchor="end")
          + f'<circle cx="110" cy="{y}" r="9" fill="{c["green"]}"/>'
          + text(110, y - 26, "A 检查：租约有效", c, 12.5, fill=c["green"], weight=700, anchor="middle") + "</g>")
    f.add(f'<g {f.step(1, 16)}><rect x="150" y="{y - 13}" width="410" height="26" rx="6" fill="url(#hatch)" stroke="{c["accent"]}" stroke-dasharray="5 4"/>'
          + text(355, y + 4.5, "停顿", c, 12.5, fill=c["accent"], weight=700, anchor="middle") + "</g>")
    f.add(f'<g {f.step(2, 34)}><line x1="250" y1="{y - 38}" x2="250" y2="{y + 13}" stroke="{c["accent"]}" stroke-width="2"/>'
          + text(250, y - 46, "租约过期", c, 12.5, fill=c["accent"], weight=700, anchor="middle") + "</g>")
    f.add(f'<g {f.step(3, 50)}><line x1="410" y1="{y - 38}" x2="410" y2="{y + 13}" stroke="{c["blue"]}" stroke-width="2"/>'
          + text(410, y - 46, "B 接手并写入", c, 12.5, fill=c["blue"], weight=700, anchor="middle") + "</g>")
    f.add(f'<g {f.step(4, 64)}><circle cx="600" cy="{y}" r="9" fill="{c["accent"]}"/>'
          + text(600, y - 26, "A 发出写入", c, 12.5, fill=c["accent"], weight=700, anchor="middle") + "</g>")
    f.add(f'<g {f.step(5, 78)}><path d="M150 {y + 30} v8 h410 v-8" fill="none" stroke="{c["muted"]}" stroke-width="1.6"/>'
          + text(355, y + 62, "检查与写入之间隔着的这段空白，检查并不覆盖", c, 13, anchor="middle", fill=c["ink"], weight=700)
          + text(355, y + 82, "检查发生在 A 这一侧，而状态由存储那一侧决定", c, 12, anchor="middle", fill=c["muted"]) + "</g>")
    return f.render()


# ---------------------------------------------------------------- figure 3
def fig_fencing(c):
    f = Fig(720, 352, "时序图：锁服务给 Client 1 发 token 33，给 Client 2 发 token 34；存储先接受带 34 的写入，随后拒绝迟到的带 33 的写入", 14, c)
    xs = dict(lock=82, c1=232, c2=382, st=540)
    names = dict(lock=("锁服务", c["plum"]), c1=("Client 1", c["accent"]), c2=("Client 2", c["blue"]), st=("存储", c["ink"]))
    for k, x in xs.items():
        n, col = names[k]
        f.add(f'<rect x="{x - 50}" y="8" width="100" height="32" rx="8" fill="{c["surface"]}" stroke="{col}" stroke-width="1.6"/>')
        f.add(text(x, 29, n, c, 13, anchor="middle", weight=700, fill=col))
        f.add(f'<line x1="{x}" y1="40" x2="{x}" y2="336" stroke="{c["line2"]}" stroke-dasharray="4 4"/>')

    # 1: lock -> c1 (33)
    f.add(f'<g {f.step(0, 0)}>' + arrow(xs["lock"], 84, xs["c1"] - 2, 84, c["plum"], 2)
          + text((xs["lock"] + xs["c1"]) / 2, 77, "租约 + token = 33", c, 12, anchor="middle", fill=c["plum"], weight=700) + "</g>")
    # 2: c1 pause
    f.add(f'<g {f.step(1, 14)}><rect x="{xs["c1"] - 8}" y="104" width="16" height="132" rx="4" fill="{c["accent_soft"]}" stroke="{c["accent"]}" stroke-dasharray="4 3"/>'
          + text(xs["c1"] + 16, 212, "长时间停顿", c, 12, fill=c["accent"], weight=700)
          + text(xs["c1"] + 16, 228, "租约已过期", c, 11, fill=c["muted"]) + "</g>")
    # 3: lock -> c2 (34)
    f.add(f'<g {f.step(2, 28)}>' + arrow(xs["lock"], 128, xs["c2"] - 2, 128, c["plum"], 2)
          + text(312, 121, "租约 + token = 34", c, 12, anchor="middle", fill=c["plum"], weight=700) + "</g>")
    # 4: c2 -> storage (34)
    f.add(f'<g {f.step(3, 44)}>' + arrow(xs["c2"], 176, xs["st"] - 2, 176, c["blue"], 2.4)
          + text((xs["c2"] + xs["st"]) / 2, 169, "write(token = 34)", c, 12, anchor="middle", fill=c["blue"], weight=700)
          + f'<rect x="556" y="152" width="154" height="48" rx="8" fill="{c["green_soft"]}" stroke="{c["green"]}"/>'
          + text(633, 172, "已见最大 token = 34", c, 12, anchor="middle", fill=c["green"], weight=700)
          + text(633, 189, "接受并记下", c, 11.5, anchor="middle", fill=c["muted"]) + "</g>")
    # 5: c1 wakes, -> storage (33)
    f.add(f'<g {f.step(4, 62)}>' + text(xs["c1"] - 14, 262, "醒来", c, 12, anchor="end", fill=c["accent"], weight=700)
          + f'<line x1="{xs["c1"]}" y1="270" x2="{xs["st"] - 34}" y2="270" stroke="{c["accent"]}" stroke-width="2.4"/>'
          + text(468, 263, "write(token = 33)", c, 12, anchor="middle", fill=c["accent"], weight=700) + "</g>")
    f.add(f'<g {f.step(5, 76)}>' + cross(xs["st"] - 20, 270, c["accent"])
          + f'<rect x="556" y="246" width="154" height="48" rx="8" fill="{c["accent_soft"]}" stroke="{c["accent"]}"/>'
          + text(633, 266, "33 &lt; 34：token 倒退", c, 12, anchor="middle", fill=c["accent"], weight=700)
          + text(633, 283, "拒绝，状态保持不变", c, 11.5, anchor="middle", fill=c["muted"]) + "</g>")
    return f.render()


# ---------------------------------------------------------------- figure 4
def fig_gate(c):
    f = Fig(720, 230, "类比图：门禁记住当前有效的是第 7 代卡，旧的第 6 代卡刷不开，新的第 7 代卡放行", 11, c)
    # door
    f.add(f'<rect x="318" y="26" width="120" height="178" rx="10" fill="{c["surface2"]}" stroke="{c["line2"]}" stroke-width="1.6"/>')
    f.add(text(378, 54, "门 / 读卡器", c, 13, anchor="middle", weight=700))
    f.add(f'<rect x="334" y="70" width="88" height="56" rx="8" fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="1.4"/>')
    f.add(text(378, 92, "记着：", c, 11.5, anchor="middle", fill=c["muted"]))
    f.add(text(378, 113, "当前有效 = 7", c, 13, anchor="middle", weight=700))
    f.add(text(378, 152, "只认不小于", c, 11.5, anchor="middle", fill=c["muted"]))
    f.add(text(378, 170, "自己记着的代数", c, 11.5, anchor="middle", fill=c["muted"]))

    # cards: idle on the left, slide to the door in turn
    def card(y, fill, stroke, l1, l2, idx, t_in, t_out):
        return (f'<g class="mv mv{idx}"><rect x="40" y="{y}" width="150" height="56" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
                + text(115, y + 24, l1, c, 13, anchor="middle", weight=700, fill=stroke)
                + text(115, y + 43, l2, c, 11.5, anchor="middle", fill=c["muted"]) + "</g>")

    f.add(card(40, c["accent_soft"], c["accent"], "旧卡 · 第 6 代", "还握在旧执行者手里", 1, 10, 40))
    f.add(card(134, c["blue_soft"], c["blue"], "新卡 · 第 7 代", "换发给新执行者", 2, 54, 84))

    f.add(f'<g {f.step(1, 24)}>' + arrow(440, 68, 494, 68, c["accent"], 2.2)
          + f'<rect x="500" y="40" width="200" height="56" rx="10" fill="{c["accent_soft"]}" stroke="{c["accent"]}"/>'
          + text(600, 64, "拒绝：6 &lt; 7", c, 13.5, anchor="middle", fill=c["accent"], weight=700)
          + text(600, 83, "卡还在手里，门不会开", c, 11.5, anchor="middle", fill=c["muted"]) + "</g>")
    f.add(f'<g {f.step(2, 68)}>' + arrow(440, 162, 494, 162, c["green"], 2.2)
          + f'<rect x="500" y="134" width="200" height="56" rx="10" fill="{c["green_soft"]}" stroke="{c["green"]}"/>'
          + text(600, 158, "放行：7 ≥ 7", c, 13.5, anchor="middle", fill=c["green"], weight=700)
          + text(600, 177, "当前这一代的卡", c, 11.5, anchor="middle", fill=c["muted"]) + "</g>")

    css = (
        f"@keyframes m1{{0%,8%{{transform:translateX(0);opacity:1}}20%,92%{{transform:translateX(128px);opacity:1}}97%,100%{{transform:translateX(0);opacity:0}}}}"
        f"@keyframes m2{{0%,50%{{transform:translateX(0);opacity:1}}62%,92%{{transform:translateX(128px);opacity:1}}97%,100%{{transform:translateX(0);opacity:0}}}}"
        f".mv{{animation-duration:{f.dur}s;animation-iteration-count:infinite;animation-timing-function:ease-in-out}}"
        ".mv1{animation-name:m1}.mv2{animation-name:m2}"
    )
    return f.render(css)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("01-stale-write", fig_timeline), ("02-check-gap", fig_gap),
                     ("03-fencing-token", fig_fencing), ("04-gate-card", fig_gate)]:
        for mode, pal in [("light", LIGHT), ("dark", DARK)]:
            (OUT / f"{name}-{mode}.svg").write_text(fn(pal), encoding="utf-8")
            print("wrote", f"{name}-{mode}.svg")


if __name__ == "__main__":
    main()
