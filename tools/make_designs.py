"""Make 4 design directions of Trading Compass: designs/design-1.html to design-4.html.

Each page is the full working app (same data, same buttons) with a different look on top.
Run again after changing index.html so the designs stay in sync:
  python3 -I /Users/MikaellaBabili1/ai-workshop/projects/trading-compass/tools/make_designs.py
"""
import re
from pathlib import Path

APP = Path('/Users/MikaellaBabili1/ai-workshop/projects/trading-compass')
OUT = APP / 'designs'

FONTS = 'https://fonts.googleapis.com/css2?{}&display=swap'

DESIGNS = [
    {
        'name': 'Trading terminal',
        'idea': 'Dark and dense, like a Bloomberg screen. Amber and green on black, numbers in monospace.',
        'fonts': 'family=IBM+Plex+Mono:wght@400;600;700&family=IBM+Plex+Sans:wght@400;600;700',
        'css': '''
  :root {
    --bg: #07090c; --panel: #0f141a; --col: #0b0f14; --text: #e8e6df; --muted: #8b949e; --line: #1f2a35;
    --accent: #ffb000; --accent-soft: #2a2000; --act: #ffb000; --act-soft: #2a2000;
    --wait: #8b949e; --wait-soft: #161c23; --done: #00d47e; --done-soft: #00291a; --bad: #ff4d4f; --bad-soft: #2d0d0e;
    --shadow: none;
  }
  body { font-family: "IBM Plex Sans", -apple-system, sans-serif; font-size: 13.5px; }
  .brand h1 { font-family: "IBM Plex Mono", monospace; text-transform: uppercase; letter-spacing: .08em; font-size: 18px; color: var(--accent); }
  .stat b, .prio, .count, .letter, .badge { font-family: "IBM Plex Mono", monospace; }
  .stat { border-radius: 4px; border-color: var(--line); }
  .stat b { color: var(--accent); }
  .card, .action, .col, .tabs, .tabs button, input, select, .primary, .ghost, .letter, .prio, .chip, .banner { border-radius: 3px !important; }
  .card, .action { border-color: var(--line); }
  .card:hover, .action:hover { border-color: var(--accent); }
  .tabs { border: 1px solid var(--line); }
  .tabs button.active { background: var(--accent); color: #000; }
  .primary, .letter { color: #000; }
  .col > header { text-transform: uppercase; letter-spacing: .06em; font-size: 12px; color: var(--accent); }
  .actions-list h3 { text-transform: uppercase; letter-spacing: .06em; font-size: 12px; color: var(--accent); }
  .backup-box button { background: var(--panel); color: var(--text); border: 1px solid var(--line); border-radius: 3px; }
'''},
    {
        'name': 'Private bank',
        'idea': 'Calm and premium, like a Swiss private bank. Ivory, navy and a touch of gold, serif headings.',
        'fonts': 'family=Cormorant+Garamond:wght@500;600;700&family=Inter:wght@400;500;600',
        'css': '''
  :root {
    --bg: #f7f3ec; --panel: #fffdf9; --col: #efe8dc; --text: #1b2a41; --muted: #6b7280; --line: #e2d8c6;
    --accent: #1b2a41; --accent-soft: #e8e3d8; --act: #9a6b1f; --act-soft: #f6ead2;
    --wait: #5b6472; --wait-soft: #efebe3; --done: #2f6b4f; --done-soft: #e3efe7; --bad: #9b2c2c; --bad-soft: #f6e3e1;
    --shadow: 0 1px 2px rgba(27,42,65,.05);
  }
  body { font-family: Inter, -apple-system, sans-serif; }
  .brand h1, .col > header, .actions-list h3, .actions-list h2, dialog h2, .card strong { font-family: "Cormorant Garamond", Georgia, serif; }
  .brand h1 { font-size: 26px; font-weight: 600; }
  .brand svg { color: #b08d4a; }
  .card strong { font-size: 18px; font-weight: 600; }
  .col > header, .actions-list h3 { font-size: 18px; font-weight: 600; }
  .stat b { font-family: "Cormorant Garamond", Georgia, serif; font-size: 30px; font-weight: 600; }
  .top { border-bottom: 1px solid var(--line); margin-bottom: 14px; padding-bottom: 14px; }
  .tabs { background: none; gap: 2px; }
  .tabs button.active { background: none; box-shadow: none; color: var(--text); border-bottom: 2px solid #b08d4a; border-radius: 0; }
  .letter { background: #b08d4a; }
  .chip.hl { background: #f3ead6; color: #7a5a1c; }
  .backup-box button { background: var(--panel); color: var(--text); border: 1px solid var(--line); border-radius: 6px; }
'''},
    {
        'name': 'Fintech app',
        'idea': 'Bright and bold, like Revolut or Trade Republic. White, violet gradient, big rounded cards.',
        'fonts': 'family=Plus+Jakarta+Sans:wght@400;600;700;800',
        'css': '''
  :root {
    --bg: #f4f4fb; --panel: #ffffff; --col: #ebebf7; --text: #111127; --muted: #6b6b85; --line: #e4e4f0;
    --accent: #5b3df5; --accent-soft: #ece8ff; --act: #d9480f; --act-soft: #fff0e6;
    --wait: #5c5f77; --wait-soft: #f0f0f7; --done: #0f9d58; --done-soft: #e3f6ec; --bad: #e03131; --bad-soft: #ffe8e8;
    --shadow: 0 4px 18px rgba(40, 30, 120, .07);
  }
  body { font-family: "Plus Jakarta Sans", -apple-system, sans-serif; }
  .top { background: linear-gradient(120deg, #5b3df5, #9b5cf6 60%, #e64980); color: #fff; padding-bottom: 18px; margin-bottom: 16px; }
  .brand svg, .brand p { color: #fff; opacity: .9; }
  .brand h1 { font-weight: 800; font-size: 22px; }
  .tabs { background: rgba(255,255,255,.18); border-radius: 999px; }
  .tabs button { color: #fff; border-radius: 999px; }
  .tabs button.active { background: #fff; color: var(--accent); }
  .backup-box, .backup-box #backupStatus { color: #fff; }
  .backup-box button { background: rgba(255,255,255,.2); color: #fff; border: 0; border-radius: 999px; }
  #backupStatus.stale { color: #ffe066; }
  .stat { border: 0; border-radius: 18px; box-shadow: var(--shadow); }
  .stat b { font-size: 26px; font-weight: 800; color: var(--accent); }
  .card, .action { border: 0; border-radius: 16px; box-shadow: var(--shadow); }
  .col { border-radius: 20px; }
  .primary { border-radius: 999px; padding: 9px 18px; }
  .chip { border-radius: 999px; }
'''},
    {
        'name': 'Aegean',
        'idea': 'Personal and calm: Greek island blue and white with warm sand, a nod to your roots and to yoga.',
        'fonts': 'family=DM+Serif+Display&family=DM+Sans:wght@400;500;700',
        'css': '''
  :root {
    --bg: #fbf8f2; --panel: #ffffff; --col: #eef3f8; --text: #0e2a47; --muted: #5d7186; --line: #dde6ef;
    --accent: #0d5eaf; --accent-soft: #e3eefa; --act: #c2410c; --act-soft: #fdeee4;
    --wait: #567089; --wait-soft: #eef3f8; --done: #1f7a5c; --done-soft: #e2f3ec; --bad: #b42318; --bad-soft: #fde8e6;
    --shadow: 0 2px 10px rgba(13, 94, 175, .06);
  }
  body { font-family: "DM Sans", -apple-system, sans-serif; }
  .brand h1, .actions-list h2 { font-family: "DM Serif Display", Georgia, serif; font-weight: 400; font-size: 26px; color: var(--accent); }
  .top { border-bottom: 3px solid var(--accent); margin-bottom: 14px; }
  .tabs { background: var(--accent-soft); border-radius: 999px; }
  .tabs button { border-radius: 999px; }
  .tabs button.active { background: var(--accent); color: #fff; }
  .stat { border-radius: 16px; border-color: var(--line); }
  .stat b { color: var(--accent); font-family: "DM Serif Display", Georgia, serif; font-weight: 400; font-size: 28px; }
  .card, .action { border-radius: 14px; }
  .col { border-radius: 18px; }
  .col > header { color: var(--accent); }
  .primary { border-radius: 999px; }
  .backup-box button { background: var(--panel); color: var(--accent); border: 1px solid var(--line); border-radius: 999px; font-weight: 500; }
'''},
]

SWITCHER_CSS = '''
  .design-bar { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; padding: 8px 20px; background: #111; color: #eee; font: 12px/1.4 -apple-system, sans-serif; }
  .design-bar a { color: #ccc; text-decoration: none; padding: 3px 10px; border-radius: 999px; border: 1px solid #444; }
  .design-bar a.here { background: #fff; color: #111; border-color: #fff; }
  .design-bar span { margin-right: 6px; }
  .design-bar em { flex-basis: 100%; color: #aaa; font-style: normal; }
'''


def switcher(current):
    links = ['<a href="index.html">Current</a>'] + [
        f'<a href="designs/design-{i}.html" class="{"here" if i == current else ""}">{i}. {d["name"]}</a>'
        for i, d in enumerate(DESIGNS, 1)]
    idea = DESIGNS[current - 1]['idea']
    return f'<nav class="design-bar"><span>Design directions:</span>{"".join(links)}<em>{idea}</em></nav>'


def main():
    base = (APP / 'index.html').read_text()
    # Start each design from the plain styles, without the look chosen for the main app
    base = re.sub(r'  /\* LOOK:.*?/\* END LOOK \*/\n', '', base, flags=re.S)
    base = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com[^"]*">\n', '', base)
    for marker in ('<title>Trading Compass</title>', '</style>', '<body>'):
        assert base.count(marker) == 1, f'Cannot find {marker} in index.html'
    OUT.mkdir(exist_ok=True)
    for i, d in enumerate(DESIGNS, 1):
        page = base.replace('<title>Trading Compass</title>',
                            f'<title>Compass: {d["name"]}</title>\n<base href="/">\n'
                            f'<link rel="stylesheet" href="{FONTS.format(d["fonts"])}">')
        # The design's look goes last so it wins over the main styles, in light and dark mode
        page = page.replace('</style>', d['css'] + SWITCHER_CSS + '</style>')
        page = page.replace('<body>', '<body>\n' + switcher(i))
        (OUT / f'design-{i}.html').write_text(page)
    print(f'Wrote {len(DESIGNS)} designs to {OUT}')


main()
