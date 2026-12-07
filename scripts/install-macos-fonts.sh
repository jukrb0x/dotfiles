#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd -- "$script_dir/.." && pwd)"
brewfile="$repo_root/packages/Brewfile.fonts"

if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew is unavailable. Run bootstrap/macos.sh first." >&2
  exit 1
fi

brew bundle install --file="$brewfile"

openmono_version="1.001"
openmono_release="OpenMonoNerd-$openmono_version"
openmono_sha256="1ce41fc09ec180244ecc1c15d01da2b755fe49128c47964b8a23e7631dc0e667"
font_dir="$HOME/Library/Fonts/OpenMonoNerd"
font_tmp="$(mktemp -d)"
trap 'rm -rf -- "$font_tmp"' EXIT

archive="$font_tmp/$openmono_release.zip"
curl -fsSL "https://github.com/anomalyco/openmono/releases/download/v$openmono_version/$openmono_release.zip" -o "$archive"
printf '%s  %s\n' "$openmono_sha256" "$archive" | shasum -a 256 -c --status
unzip -q "$archive" "$openmono_release/ttf/*.ttf" -d "$font_tmp"

mkdir -p "$font_dir"
for font in "$font_tmp/$openmono_release/ttf/"*.ttf; do
  target="$font_dir/${font##*/}"
  cmp -s "$font" "$target" || install -m 0644 "$font" "$target"
done
