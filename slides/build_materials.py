#!/usr/bin/env python3
"""Generate the DIRI slides in three formats from slides.json (single source).

Outputs:
  - index.html        reveal.js deck (library loaded from a pinned CDN)
  - diri-slides.pptx  PowerPoint deck (python-pptx)
  - diri-slides.pdf   produced by converting the pptx with LibreOffice
                      (done by the GitHub Actions workflow / locally)

Edit slides.json, then run:  python3 build_materials.py
The GitHub Actions workflow regenerates and commits all three formats.
"""
import html
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
DATA = json.loads((HERE / "slides.json").read_text(encoding="utf-8"))
REVEAL_VERSION = "6.0.2"
CDN = f"https://cdn.jsdelivr.net/npm/reveal.js@{REVEAL_VERSION}/dist"


def esc(text):
    return html.escape(text, quote=True)


def note_html(slide):
    if not slide.get("note"):
        return ""
    kind = slide.get("note_kind", "plain")
    label = f"<strong>{esc(slide['note_label'])}</strong>" if slide.get("note_label") else ""
    return f'<div class="note-box note-{kind}">{label}{esc(slide["note"])}</div>'


def cards_html(slide):
    cards = slide.get("cards", [])
    cols = 2 if len(cards) == 4 else 3
    parts = [f'<div class="cards cols-{cols}">']
    for card in cards:
        parts.append('<div class="card">')
        if card.get("num"):
            parts.append(f'<div class="num">{esc(card["num"])}</div>')
        parts.append(f"<h3>{esc(card['title'])}</h3>")
        if card.get("items"):
            parts.append('<ul class="check">')
            for item in card["items"]:
                parts.append(f"<li>{esc(item)}</li>")
            parts.append("</ul>")
        else:
            parts.append(f"<p>{esc(card['text'])}</p>")
        parts.append("</div>")
    parts.append("</div>")
    return "".join(parts)


def slide_html(slide):
    kind = slide["type"]
    if kind == "cover":
        lead = esc(slide["lead"]).replace("\n", "<br>")
        note = esc(slide["note"]).replace("\n", "<br>")
        note = note.replace(
            "ウェブサイト解説ページ",
            f'<a href="{DATA["guide_url"]}">ウェブサイト解説ページ</a>',
        )
        return f"""<section class="cover">
<div class="cover-inner">
<p class="brand">DIRI</p>
<p class="brand-sub">Domain Integrity Research Initiative</p>
<div class="cover-rule"></div>
<h1>失効ドメイン転用と<br>リンク管理</h1>
<p class="lead">{lead}</p>
<p class="cover-note">{note}</p>
</div>
</section>"""
    parts = ["<section>"]
    if slide.get("kicker"):
        parts.append(f'<p class="kicker">{esc(slide["kicker"])}</p>')
    parts.append(f"<h2>{esc(slide['title'])}</h2>")
    if kind in ("cards", "checklist"):
        parts.append(cards_html(slide))
    elif kind == "bullets":
        cls = "check big" if slide.get("checklist") else "big"
        parts.append(f'<ul class="{cls}">')
        for item in slide["bullets"]:
            parts.append(f"<li>{esc(item)}</li>")
        parts.append("</ul>")
    elif kind == "table":
        table = slide["table"]
        parts.append("<table><thead><tr>")
        for cell in table["head"]:
            parts.append(f"<th>{esc(cell)}</th>")
        parts.append("</tr></thead><tbody>")
        for row in table["rows"]:
            parts.append("<tr>")
            for i, cell in enumerate(row):
                tag = "th" if i == 0 else "td"
                scope = ' scope="row"' if i == 0 else ""
                parts.append(f"<{tag}{scope}>{esc(cell)}</{tag}>")
            parts.append("</tr>")
        parts.append("</tbody></table>")
    if slide.get("lead"):
        parts.append(f'<p class="lead">{esc(slide["lead"])}</p>')
    parts.append(note_html(slide))
    parts.append("</section>")
    return "\n".join(parts)


def build_html():
    sections = "\n".join(slide_html(s) for s in DATA["slides"])
    page = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="DIRI（Domain Integrity Research Initiative）は、失効ドメインの再取得・転用によるリンク先の変化を公開情報で調査する、個人のセキュリティ研究者による独立した調査プロジェクトです（企業・団体・行政機関とは関係ありません）。そのスライドです。">
<title>スライド — 失効ドメイン転用とリンク管理 | DIRI</title>
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="canonical" href="https://diri-research.github.io/pr/slides/">
<meta property="og:type" content="website">
<meta property="og:title" content="スライド — 失効ドメイン転用とリンク管理 | DIRI">
<meta property="og:description" content="DIRI（Domain Integrity Research Initiative）は、失効ドメインの再取得・転用によるリンク先の変化を公開情報で調査する、個人のセキュリティ研究者による独立した調査プロジェクトです（企業・団体・行政機関とは関係ありません）。">
<meta property="og:url" content="https://diri-research.github.io/pr/slides/">
<!-- reveal.js {REVEAL_VERSION} (MIT License), loaded from the jsDelivr CDN -->
<link rel="stylesheet" href="{CDN}/reset.css">
<link rel="stylesheet" href="{CDN}/reveal.css">
<link rel="stylesheet" href="{CDN}/theme/white.css">
<style>
:root{{--navy:#0b2447;--sky:#5b9ce6;--pale:#edf3fa;--ink:#17233a;--sub:#3f4d63;--line:#b9cadd;--link:#0a4d9e;--warn-bg:#fdf3e0;--ok:#14532d;--ok-bg:#e7f4ec}}
body{{font-family:"Hiragino Kaku Gothic ProN","Hiragino Sans","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif;background:radial-gradient(circle at 90% 0%,rgba(91,156,230,.35),transparent 26rem),linear-gradient(160deg,#d7e5f4,#e3ecf7 55%,#eef3fa)}}
.reveal{{font-family:inherit;color:var(--ink);font-size:30px}}
.reveal .slides section{{text-align:left;background:#fff;border:1px solid var(--line);border-radius:24px;box-shadow:0 18px 48px rgba(11,36,71,.18);padding:36px 52px;box-sizing:border-box;height:660px}}
.reveal .slides section::before{{content:"";position:absolute;inset:0 0 auto 0;height:6px;border-radius:24px 24px 0 0;background:linear-gradient(90deg,var(--navy),var(--sky))}}
.reveal h1,.reveal h2,.reveal h3{{font-family:inherit;color:var(--navy);text-transform:none;letter-spacing:0}}
.reveal h1{{font-size:64px;line-height:1.3;margin:0 0 20px}}
.reveal h2{{font-size:40px;line-height:1.35;margin:0 0 18px}}
.reveal h3{{font-size:26px;line-height:1.45;margin:0 0 10px}}
.reveal p{{line-height:1.7}}
.reveal a{{color:var(--link);text-decoration:underline;text-underline-offset:3px}}
.reveal a:focus-visible{{outline:3px solid #9a5b00;outline-offset:3px}}
.kicker{{font-size:19px;font-weight:700;letter-spacing:.14em;color:var(--navy);margin:0 0 12px}}
.lead{{font-size:26px;line-height:1.75;color:var(--sub);margin:22px 0 0}}
.cards{{display:grid;gap:18px;width:100%}}
.cards.cols-3{{grid-template-columns:repeat(3,1fr)}}
.cards.cols-2{{grid-template-columns:repeat(2,1fr)}}
.card{{border:1px solid var(--line);border-radius:16px;padding:19px 22px;background:#fff;box-shadow:0 6px 20px rgba(11,36,71,.08)}}
.card p{{margin:0;font-size:22px;line-height:1.7;color:var(--sub)}}
.num{{font-size:40px;font-weight:800;color:var(--navy);line-height:1.2;margin-bottom:6px}}
.reveal ul.big{{font-size:30px;line-height:1.75;margin:0 0 0 1.2em}}
.reveal ul.big li{{margin-bottom:.6em}}
.reveal ul.check{{list-style:none;margin:0;padding:0;font-size:23px;line-height:1.65;color:var(--sub)}}
.reveal ul.check li{{padding-left:1.6em;position:relative;margin-bottom:.55em}}
.reveal ul.check li::before{{content:"☐";position:absolute;left:0;color:var(--navy);font-weight:800}}
.reveal ul.check.big{{font-size:27px;color:var(--ink)}}
.note-box{{margin-top:20px;border-radius:14px;padding:14px 20px;font-size:21px;line-height:1.65;background:var(--pale);border:1px solid var(--line)}}
.note-trainer{{background:var(--ok-bg);border-color:#9fc7ae}}
.note-trainer strong{{color:var(--ok)}}
.note-warn{{background:var(--warn-bg);border-color:#d9b36c}}
.reveal table{{border-collapse:collapse;width:100%;font-size:20px;line-height:1.45;margin:0}}
.reveal th,.reveal td{{border:1px solid var(--line);padding:7px 12px;text-align:left;vertical-align:top}}
.reveal thead th{{background:var(--pale);color:var(--navy)}}
.reveal tbody th{{background:var(--pale);color:var(--navy);white-space:nowrap}}
.reveal .slides section.cover{{background:radial-gradient(circle at 88% 8%,rgba(91,156,230,.45),transparent 22rem),radial-gradient(rgba(255,255,255,.14) 1px,transparent 1.5px),linear-gradient(135deg,#081c38,var(--navy) 55%,#123a6e);background-size:auto,1.6rem 1.6rem,auto;color:#fff;border-color:var(--navy);display:flex;align-items:center;justify-content:center}}
.cover-inner{{max-width:920px;margin:0 auto;text-align:center}}
.cover .brand{{font-size:40px;font-weight:800;letter-spacing:.34em;text-indent:.34em;color:#fff;margin:0 0 6px}}
.cover .brand-sub{{font-size:18px;letter-spacing:.14em;color:#c9dcf2;margin:0}}
.cover-rule{{width:72px;height:5px;border-radius:999px;background:linear-gradient(90deg,#fff,var(--sky));margin:26px auto}}
.cover h1{{color:#fff}}
.cover .lead{{color:#eef4fc;margin:0}}
.cover-note{{font-size:19px;line-height:1.7;color:#c9dcf2;margin:26px 0 0}}
.cover-note a{{color:#fff}}
.deck-nav{{position:fixed;top:14px;left:14px;z-index:60;display:flex;gap:8px;flex-wrap:wrap}}
.deck-nav a{{background:rgba(255,255,255,.95);border:1px solid var(--line);border-radius:999px;padding:8px 16px;font-size:15px;font-weight:700;color:var(--navy);text-decoration:none;box-shadow:0 4px 14px rgba(11,36,71,.12)}}
.deck-nav a:hover{{text-decoration:underline;text-underline-offset:3px}}
.deck-nav a:focus-visible{{outline:3px solid #9a5b00;outline-offset:3px}}
.reveal .slide-number{{background:rgba(11,36,71,.85);font-size:15px}}
html.no-reveal body{{overflow:auto}}
html.no-reveal .reveal .slides{{position:static;width:auto;height:auto;transform:none!important}}
html.no-reveal .reveal .slides section{{position:static;display:block!important;width:min(1180px,94vw);height:auto;margin:24px auto;opacity:1!important;visibility:visible!important;transform:none!important}}
@media print{{.deck-nav{{display:none}}}}
</style>
</head>
<body>
<nav class="deck-nav" aria-label="サイトナビゲーション">
<a href="../">← DIRIサイトへ戻る</a>
<a href="../guide/">解説ページ</a>
<a href="../resources/">関連資料</a>
<a href="https://diri-research.github.io/report/">注意情報</a>
</nav>
<div class="reveal">
<div class="slides">
{sections}
</div>
</div>
<script src="{CDN}/reveal.js"></script>
<script>
if (typeof Reveal === "undefined") {{
  document.documentElement.classList.add("no-reveal");
}} else {{
  Reveal.initialize({{
    width: 1280,
    height: 720,
    margin: 0.04,
    minScale: 0.2,
    maxScale: 2,
    hash: true,
    controls: true,
    progress: true,
    slideNumber: "c/t",
    transition: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "none" : "slide",
    pdfSeparateFragments: false
  }});
}}
</script>
</body>
</html>
"""
    (HERE / "index.html").write_text(page, encoding="utf-8")
    print("index.html written", len(page))


# ---------------------------------------------------------------- pptx ----
NAVY = "0B2447"
SKY = "5B9CE6"
PALE = "EDF3FA"
INK = "17233A"
SUB = "3F4D63"
LINE = "B9CADD"
WHITE = "FFFFFF"
WARN_BG = "FDF3E0"
WARN_LINE = "D9B36C"
OK = "14532D"
OK_BG = "E7F4EC"
OK_LINE = "9FC7AE"
FONT = "Yu Gothic"


def build_pptx():
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.oxml.ns import qn
    from pptx.util import Inches, Pt, Emu

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    W, H = 13.333, 7.5

    def rgb(hexcolor):
        return RGBColor.from_string(hexcolor)

    def set_font(run, size, bold=False, color=INK):
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
        run.font.name = FONT
        rpr = run._r.get_or_add_rPr()
        for tag in ("a:latin", "a:ea", "a:cs"):
            el = rpr.find(qn(tag))
            if el is None:
                el = rpr.makeelement(qn(tag), {})
                rpr.append(el)
            el.set("typeface", FONT)

    def rect(slide, x, y, w, h, fill, line=None, round_=False, radius=0.08):
        shape_type = 5 if round_ else 1  # ROUNDED_RECTANGLE / RECTANGLE
        shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
        if round_:
            try:
                shape.adjustments[0] = radius
            except Exception:
                pass
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(fill)
        if line:
            shape.line.color.rgb = rgb(line)
            shape.line.width = Pt(1.25)
        else:
            shape.line.fill.background()
        shape.shadow.inherit = False
        return shape

    def text(slide, x, y, w, h, runs, size=20, bold=False, color=INK,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.35,
             space_after=6):
        """runs: str, or list of paragraphs; each paragraph str or list of (text, dict)."""
        box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        if isinstance(runs, str):
            runs = runs.split("\n")
        for i, para in enumerate(runs):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = line_spacing
            p.space_after = Pt(space_after)
            if isinstance(para, str):
                para = [(para, {})]
            for txt, opts in para:
                run = p.add_run()
                run.text = txt
                set_font(run, opts.get("size", size), opts.get("bold", bold),
                         opts.get("color", color))
        return box

    def note_box(slide, slide_data, y=6.05, h=0.95):
        if not slide_data.get("note"):
            return
        long_note = len(slide_data["note"]) > 105
        if long_note:
            y, h = 5.82, 1.18
        kind = slide_data.get("note_kind", "plain")
        fill, line = {"trainer": (OK_BG, OK_LINE), "warn": (WARN_BG, WARN_LINE)}.get(
            kind, (PALE, LINE))
        rect(slide, 0.7, y, W - 1.4, h, fill, line, round_=True, radius=0.12)
        runs = []
        if slide_data.get("note_label"):
            runs.append((slide_data["note_label"],
                         {"bold": True, "color": OK if kind == "trainer" else INK}))
        runs.append((slide_data["note"], {}))
        text(slide, 1.0, y + 0.12, W - 2.0, h - 0.2, [runs], size=15 if long_note else 16.5,
             line_spacing=1.4, anchor=MSO_ANCHOR.MIDDLE)

    def header(slide, slide_data, index, total):
        rect(slide, 0, 0, W, 0.09, NAVY)
        rect(slide, W * 0.55, 0, W * 0.45, 0.09, SKY)
        if slide_data.get("kicker"):
            text(slide, 0.7, 0.38, 10, 0.45, slide_data["kicker"],
                 size=15, bold=True, color=NAVY)
        text(slide, 0.7, 0.82, W - 1.4, 1.15, slide_data["title"],
             size=33, bold=True, color=NAVY, line_spacing=1.25)
        text(slide, 0.7, H - 0.48, 6, 0.35, "DIRI — Domain Integrity Research Initiative",
             size=11, color=SUB)
        text(slide, W - 2.2, H - 0.48, 1.5, 0.35, f"{index} / {total}",
             size=11, color=SUB, align=PP_ALIGN.RIGHT)

    def cards(slide, slide_data, top=2.15, height=3.55):
        items = slide_data.get("cards", [])
        cols = 2 if len(items) == 4 else 3
        rows = (len(items) + cols - 1) // cols
        gap = 0.28
        cw = (W - 1.4 - gap * (cols - 1)) / cols
        ch = (height - gap * (rows - 1)) / rows
        for i, card in enumerate(items):
            x = 0.7 + (i % cols) * (cw + gap)
            y = top + (i // cols) * (ch + gap)
            rect(slide, x, y, cw, ch, WHITE, LINE, round_=True, radius=0.07)
            ty = y + 0.2
            dense = len(items) == 4
            if card.get("num"):
                num_size = (22 if dense else 30) if len(card["num"]) <= 3 else (20 if dense else 24)
                text(slide, x + 0.3, ty, cw - 0.6, 0.5, card["num"],
                     size=num_size, bold=True, color=NAVY)
                ty += 0.46 if dense else 0.68
            text(slide, x + 0.3, ty, cw - 0.6, 0.55, card["title"],
                 size=18 if dense else 20, bold=True, color=NAVY, line_spacing=1.3)
            ty += (0.5 if dense else 0.58) if len(card["title"]) <= 16 else 0.95
            if card.get("items"):
                paras = [[("☐ ", {"color": NAVY, "bold": True}), (item, {})]
                         for item in card["items"]]
                text(slide, x + 0.3, ty, cw - 0.55, y + ch - ty - 0.15, paras,
                     size=16.5, color=SUB, line_spacing=1.4, space_after=8)
            else:
                text(slide, x + 0.3, ty, cw - 0.6, y + ch - ty - 0.15,
                     card["text"], size=15.5 if len(items) == 4 else 17, color=SUB, line_spacing=1.45)

    total = len(DATA["slides"])
    for index, slide_data in enumerate(DATA["slides"], 1):
        slide = prs.slides.add_slide(blank)
        kind = slide_data["type"]
        if kind == "cover":
            rect(slide, 0, 0, W, H, NAVY)
            rect(slide, 0, 0, W, 0.09, SKY)
            text(slide, 1.5, 0.85, W - 3, 0.7, "D I R I", size=30, bold=True,
                 color=WHITE, align=PP_ALIGN.CENTER)
            text(slide, 1.5, 1.55, W - 3, 0.45, "Domain Integrity Research Initiative",
                 size=15, color="C9DCF2", align=PP_ALIGN.CENTER)
            rect(slide, W / 2 - 0.55, 2.2, 1.1, 0.07, SKY, round_=True, radius=0.5)
            text(slide, 1.2, 2.5, W - 2.4, 1.9, "失効ドメイン転用と\nリンク管理",
                 size=46, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
                 line_spacing=1.3)
            text(slide, 1.7, 4.55, W - 3.4, 1.1, slide_data["lead"],
                 size=20, color="EEF4FC", align=PP_ALIGN.CENTER, line_spacing=1.6)
            note = slide_data["note"] + f"\n{DATA['guide_url']}"
            text(slide, 1.7, 5.72, W - 3.4, 1.5, note,
                 size=12.5, color="C9DCF2", align=PP_ALIGN.CENTER, line_spacing=1.55)
            continue

        rect(slide, 0, 0, W, H, WHITE)
        header(slide, slide_data, index, total)
        if kind in ("cards", "checklist"):
            top = 2.05
            height = 3.75 if slide_data.get("note") else 4.55
            if slide_data.get("lead"):
                height = 3.05
            cards(slide, slide_data, top=top, height=height)
            if slide_data.get("lead"):
                text(slide, 0.7, top + height + 0.25, W - 1.4, 0.7,
                     slide_data["lead"], size=20, color=SUB)
        elif kind == "bullets":
            paras = []
            for item in slide_data["bullets"]:
                if slide_data.get("checklist"):
                    paras.append([("☐ ", {"color": NAVY, "bold": True}), (item, {})])
                else:
                    paras.append([("・", {"color": NAVY, "bold": True}), (item, {})])
            text(slide, 1.0, 2.1, W - 2.0, 3.6, paras,
                 size=21 if slide_data.get("checklist") else 24,
                 line_spacing=1.45, space_after=13)
        elif kind == "table":
            table_data = slide_data["table"]
            rows = [table_data["head"]] + table_data["rows"]
            shape = slide.shapes.add_table(
                len(rows), 3, Inches(0.7), Inches(1.92),
                Inches(W - 1.4), Inches(3.95))
            table = shape.table
            table.columns[0].width = Inches(2.9)
            table.columns[1].width = Inches(5.6)
            table.columns[2].width = Inches(W - 1.4 - 8.5)
            for r, row in enumerate(rows):
                table.rows[r].height = Inches(0.42)
                for c, value in enumerate(row):
                    cell = table.cell(r, c)
                    cell.margin_left = Inches(0.14)
                    cell.margin_right = Inches(0.1)
                    cell.margin_top = Inches(0.05)
                    cell.margin_bottom = Inches(0.05)
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = rgb(PALE if r == 0 or c == 0 else WHITE)
                    tf = cell.text_frame
                    tf.word_wrap = True
                    p = tf.paragraphs[0]
                    p.line_spacing = 1.22
                    run = p.add_run()
                    run.text = value
                    set_font(run, 14, bold=(r == 0 or c == 0),
                             color=NAVY if (r == 0 or c == 0) else INK)
        note_box(slide, slide_data)

    core = prs.core_properties
    core.title = "スライド — 失効ドメイン転用とリンク管理 | DIRI"
    core.author = "DIRI (Domain Integrity Research Initiative)"
    core.subject = "失効ドメインの再取得・転用によるリンク先の変化"
    core.comments = f"内容は{DATA['updated']}。詳しい解説と出典: {DATA['guide_url']}"
    out = HERE / "diri-slides.pptx"
    prs.save(out)
    print("diri-slides.pptx written", out.stat().st_size)


if __name__ == "__main__":
    build_html()
    build_pptx()
