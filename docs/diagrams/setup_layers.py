#!/usr/bin/env python3

import argparse
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
IMAGE = Path("docs/images/setup-layers.svg")


def render():
    platforms = ("macOS", "Linux", "WSL", "Windows")
    platform_nodes = []
    for x, name in zip((238, 436, 634, 832), platforms):
        center = x + 92
        platform_nodes.append(f'''    <path class="edge" d="M{center} 349 V363" marker-end="url(#arrow)"/>
    <rect class="node" x="{x}" y="365" width="184" height="46" rx="4"/>
    <text class="label" x="{center}" y="394" text-anchor="middle">{name}</text>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="539" viewBox="0 0 1060 539" role="img" aria-labelledby="title summary">
  <title id="title">Cross-platform dotfiles architecture</title>
  <desc id="summary">Bootstrap prepares chezmoi. Chezmoi apply renders shared preferences with platform-specific settings and synchronizes required tools on macOS, Linux, WSL, and Windows. Optional software is installed on demand. Git selects a personal or work commit identity through local rules.</desc>
  <defs>
    <marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0 0 L8 4 L0 8 Z" fill="#345a86"/>
    </marker>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #172840; }}
    .title {{ font-size: 31px; font-weight: 700; }}
    .label {{ font-size: 20px; font-weight: 650; }}
    .detail {{ font-size: 17px; fill: #475d75; }}
    .command {{ font-family: ui-monospace, "SFMono-Regular", Consolas, monospace; font-size: 22px; font-weight: 650; fill: #183f70; }}
    .edge {{ fill: none; stroke: #345a86; stroke-width: 1.75; }}
    .node {{ fill: #fff; stroke: #a0b0c2; }}
  </style>
  <rect width="1060" height="539" fill="#f7f9fc"/>
  <text class="title" x="44" y="52">Cross-platform dotfiles</text>
  <path d="M44 67 H1016" stroke="#c5cfdb"/>
  <g id="apply-inputs">
    <rect class="node" x="238" y="91" width="238" height="58" rx="4"/>
    <rect class="node" x="508" y="91" width="238" height="58" rx="4"/>
    <rect class="node" x="778" y="91" width="238" height="58" rx="4"/>
    <text class="label" x="357" y="127" text-anchor="middle">Shared preferences</text>
    <text class="label" x="627" y="127" text-anchor="middle">Platform settings</text>
    <text class="label" x="897" y="127" text-anchor="middle">Required package lists</text>
    <path class="edge" d="M357 149 V184" marker-end="url(#arrow)"/>
    <path class="edge" d="M627 149 V184" marker-end="url(#arrow)"/>
    <path class="edge" d="M897 149 V184" marker-end="url(#arrow)"/>
  </g>
  <g id="bootstrap">
    <text class="detail" x="120" y="210" text-anchor="middle">First setup</text>
    <rect class="node" x="44" y="222" width="152" height="77" rx="4"/>
    <text class="label" x="120" y="253" text-anchor="middle">Bootstrap</text>
    <text class="detail" x="120" y="277" text-anchor="middle">Prepares chezmoi</text>
    <path class="edge" d="M196 261 H234" marker-end="url(#arrow)"/>
  </g>
  <g id="apply">
    <rect x="238" y="187" width="778" height="131" rx="4" fill="#e4edf9" stroke="#6288b4"/>
    <text class="command" x="627" y="221" text-anchor="middle">chezmoi apply</text>
    <path d="M238 236 H1016 M762 236 V318" stroke="#a6bad3"/>
    <text class="label" x="500" y="268" text-anchor="middle">Render dotfiles for this platform</text>
    <text class="detail" x="500" y="292" text-anchor="middle">Write managed files to $HOME</text>
    <text class="label" x="889" y="268" text-anchor="middle">Sync required tools</text>
    <text class="detail" x="889" y="292" text-anchor="middle">Platform package managers</text>
  </g>
  <g id="platforms">
    <path class="edge" d="M627 318 V349 M330 349 H924"/>
{chr(10).join(platform_nodes)}
  </g>
  <g id="machine-choices">
    <path d="M44 437 H1016 M627 457 V505" stroke="#c5cfdb"/>
    <text class="detail" x="44" y="472">Per machine</text>
    <text class="label" x="238" y="472">Optional software</text>
    <text class="detail" x="238" y="500">Run an installer when needed</text>
    <text class="label" x="657" y="472">Personal or work Git identity</text>
    <text class="detail" x="657" y="500">Git selects it by project directory</text>
  </g>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render or check the README setup diagram.")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = ROOT / IMAGE
    svg = render()

    if not args.check:
        output.write_bytes(svg.encode("utf-8"))
        return

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    image_paths = re.findall(r'!\[[^\n\]]*\]\(([^\s)]+)\)', readme)
    if IMAGE.as_posix() not in image_paths:
        parser.exit(1, f"README.md: embed {IMAGE} as the setup diagram. Edit docs/diagrams/setup_layers.py to change it.\n")
    if not output.is_file() or output.read_bytes() != svg.encode("utf-8"):
        parser.exit(1, f"{IMAGE}: regenerate with python3 docs/diagrams/setup_layers.py.\n")


if __name__ == "__main__":
    main()
