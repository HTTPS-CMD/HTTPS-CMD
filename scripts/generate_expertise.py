"""Generate the Professional Expertise panels from expertise.json.

Writes assets/expertise.svg and one assets/expertise-<id>.svg per card, then
refreshes the block between the EXPERTISE markers in README.md so the image
alt text always matches the cards. Uses only the standard library.

    python scripts/generate_expertise.py
"""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
README = ROOT / "README.md"

# Same palette as scripts/generate.py.
OUTER, PANEL, PANEL_2, HAIR = "#0b1d20", "#0a2928", "#0b2227", "#168f82"
TEAL, TEXT, MUTED, SOFT = "#43ead3", "#dcfff7", "#79aaa4", "#b9ddd6"
FONT = "'Trebuchet MS',sans-serif"
CARD_W, CARD_H = 400, 326

# Icon paths: Lucide (https://lucide.dev), ISC License.
ICONS = {
    "code": '<path d="m18 16 4-4-4-4"/><path d="m6 8-4 4 4 4"/><path d="m14.5 4-5 16"/>',
    "bot": '<path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2M20 14h2M15 13v2M9 13v2"/>',
    "network": '<rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><path d="M12 12V8"/>',
    "users": '<path d="M18 21a8 8 0 0 0-16 0"/><circle cx="10" cy="8" r="5"/><path d="M22 20c0-3.37-2-6.5-4-8a5 5 0 0 0-.45-8.3"/>',
    "clapper": '<path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3Z"/><path d="m6.2 5.3 3.1 3.9"/><path d="m12.4 3.4 3.1 4"/><path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
}

SHELL = '<linearGradient id="shell" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0b625b"/><stop offset=".55" stop-color="#0c3b3d"/><stop offset="1" stop-color="#2d4f88"/></linearGradient>'


def header_svg(data: dict) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="112" viewBox="0 0 900 112" role="img" aria-label="{escape(data['title'])}">
<defs>{SHELL}<style>.title{{font:700 24px {FONT};fill:{TEXT}}}.label{{font:700 9px {FONT};fill:{TEAL};letter-spacing:1.6px}}</style></defs>
<rect width="900" height="112" rx="24" fill="{OUTER}"/><rect x="6" y="6" width="888" height="100" rx="20" fill="url(#shell)" stroke="{HAIR}"/><rect x="24" y="22" width="852" height="68" rx="18" fill="{PANEL}" stroke="#1ca596"/>
<text x="43" y="55" class="title">{escape(data['title'])}</text><text x="43" y="73" class="label">{escape(data['label'])}</text><text x="849" y="55" text-anchor="end" class="label">&gt; EXPERTISE.MAP</text>
</svg>
'''


def card_svg(card: dict) -> str:
    accent = card["accent"]
    summary = "".join(f'<text x="28" y="{121 + i * 19}" class="body">{escape(line)}</text>' for i, line in enumerate(card["summary"]))
    items = "".join(
        f'<circle cx="32" cy="{178 + i * 23}" r="3" fill="{accent}"/><text x="45" y="{183 + i * 23}" class="item">{escape(item)}</text>'
        for i, item in enumerate(card["items"])
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}" height="{CARD_H}" viewBox="0 0 {CARD_W} {CARD_H}" role="img" aria-label="{escape(card['title'])}">
<defs>{SHELL}<style>.name{{font:700 18px {FONT};fill:{TEXT}}}.kind{{font:700 10px {FONT};fill:{accent};letter-spacing:1.3px}}.body{{font:14px {FONT};fill:{MUTED}}}.item{{font:14px {FONT};fill:{SOFT}}}</style></defs>
<rect width="{CARD_W}" height="{CARD_H}" rx="22" fill="{OUTER}"/><rect x="4" y="4" width="{CARD_W - 8}" height="{CARD_H - 8}" rx="19" fill="url(#shell)" stroke="{HAIR}"/><rect x="12" y="12" width="{CARD_W - 24}" height="{CARD_H - 24}" rx="15" fill="{PANEL}" stroke="#1ca596"/>
<rect x="28" y="28" width="40" height="40" rx="12" fill="{PANEL_2}" stroke="#1aa595"/><g transform="translate(37 37) scale(.92)" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[card['icon']]}</g>
<text x="372" y="52" text-anchor="end" class="kind">{escape(card['kind'])}</text>
<text x="28" y="96" class="name">{escape(card['title'])}</text>{summary}
<path d="M28 156H372" stroke="#1c5a55" stroke-dasharray="2 7"/>
{items}
</svg>
'''


def readme_block(data: dict) -> str:
    lines = [f'<img src="./assets/expertise.svg" width="900" alt="{escape(data["title"])}" />', "", "<br>", ""]
    for card in data["cards"]:
        alt = f'{card["title"]}. {" ".join(card["summary"])} Includes: {"; ".join(card["items"])}.'
        lines.append(f'<img src="./assets/expertise-{card["id"]}.svg" width="{CARD_W}" alt="{escape(alt)}" />')
    return "\n".join(lines)


def main() -> None:
    data = json.loads((ROOT / "expertise.json").read_text(encoding="utf-8"))
    (ASSETS / "expertise.svg").write_text(header_svg(data), encoding="utf-8")
    for card in data["cards"]:
        (ASSETS / f"expertise-{card['id']}.svg").write_text(card_svg(card), encoding="utf-8")

    pattern = r"(<!-- EXPERTISE:START -->\n).*?(\n<!-- EXPERTISE:END -->)"
    readme, count = re.subn(
        pattern,
        lambda match: match.group(1) + readme_block(data) + match.group(2),
        README.read_text(encoding="utf-8"),
        flags=re.S,
    )
    if count != 1:
        raise SystemExit("README.md must contain exactly one EXPERTISE:START/END block")
    README.write_text(readme, encoding="utf-8")
    print(f"Generated {len(data['cards'])} expertise cards")


if __name__ == "__main__":
    main()
