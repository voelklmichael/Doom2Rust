"""Export the deck's files to this folder: source/, slides-with-notes.html, speaker-notes.md.

Usage: python3 -I export_deck.py <folder holding deck.json, deck.css and slides/> <this folder>
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

src, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
if src != (out / "source"):
    shutil.rmtree(out / "source", ignore_errors=True)
    (out / "source").mkdir(parents=True)
    shutil.copy(src / "deck.json", out / "source")
    shutil.copy(src / "deck.css", out / "source")
    shutil.copytree(src / "slides", out / "source" / "slides")
deck = json.loads((src / "deck.json").read_text())
css = (src / "deck.css").read_text()
fonts = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck["faces"].values())
md = [f"# {deck['title']}\n", "Speaker notes, in slide order. Talk length: 45 minutes.\n"]
parts = []
for n, sid in enumerate(deck["order"], 1):
    s = (src / "slides" / f"{sid}.html").read_text()
    m = re.search(r"<aside>(.*?)</aside>", s, re.S)
    note = html.unescape(m.group(1).strip()) if m else ""
    t = re.search(r"<h[123][^>]*>(.*?)</h[123]>|<p class=\"quote\">(.*?)</p>", s, re.S)
    title = html.unescape(re.sub(r"<[^>]+>", "", (t.group(1) or t.group(2)) if t else sid)).strip()
    title = re.sub(r"\s+", " ", title)
    md.append(f"## {n}. {title}\n\n{note}\n")
    slide = re.sub(r"<aside>.*?</aside>", "", s, flags=re.S)
    # Uploaded images live in the online deck as /_blob/<id>; locally they are assets/<id>.png.
    slide = re.sub(r'src="/_blob/(\w+)"', r'src="assets/\1.png"', slide)
    frames = f'<div class="slot"><div class="frame">{slide}</div></div>'
    if "fragment" in slide:
        clicked = slide.replace('class="overlay fragment"', 'class="overlay fragment visible"')
        frames += f'<p class="click">after the click:</p><div class="slot"><div class="frame">{clicked}</div></div>'
    note_html = "".join(f"<p>{html.escape(x)}</p>" for x in note.split("\n\n"))
    parts.append(frames + f'<div class="notes"><b>{n}. {html.escape(title)}</b>{note_html}</div>')
(out / "speaker-notes.md").write_text("\n".join(md))
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(deck['title'])}</title>{fonts}
<style>{css}
* {{ margin: 0; box-sizing: border-box; }}
body {{ background: #2b2722; padding: 32px; font-family: Inter, Arial, sans-serif; }}
.slot {{ width: 960px; height: 540px; margin: 0 auto; overflow: hidden; border-radius: 8px; }}
.frame {{ width: 1920px; height: 1080px; transform: scale(0.5); transform-origin: 0 0; }}
.frame > section {{ width: 1920px; height: 1080px; overflow: hidden; position: relative; }}
.frame table {{ width: 100%; border-collapse: collapse; }}
.frame th, .frame td {{ text-align: left; padding: .35em .6em; border-bottom: 2px solid #8884; }}
.frame .overlay.fragment.visible {{ transition: none; }}
.click {{ width: 960px; margin: 12px auto 6px; color: #F06A2B; font-size: 15px; }}
.notes {{ width: 960px; margin: 12px auto 48px; color: #e9e3d8; font-size: 17px; line-height: 1.5; }}
.notes p {{ margin-top: 6px; }}
.notes b {{ color: #F06A2B; }}
</style></head><body>{''.join(parts)}</body></html>"""
(out / "slides-with-notes.html").write_text(page)
print(len(deck["order"]), "slides")
