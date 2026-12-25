#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd -P)"
studio="${2:-$HOME/3d-cgi-animation-studio}"
[[ "$studio" = /* ]] || studio="$PWD/$studio"
target="${1:-codex}"
dirs=()
case "$target" in
 codex) dirs=("$HOME/.agents/skills");;
 claude) dirs=("$HOME/.claude/skills");;
 both) dirs=("$HOME/.agents/skills" "$HOME/.claude/skills");;
 antigravity) dirs=("$studio/.agents/skills");;
 studio) ;;
 *) echo 'Usage: bash install.sh [codex|claude|both|antigravity|studio] [new-path]' >&2; exit 2;;
esac
if [[ -e "$studio" || -L "$studio" || $# -gt 2 ]]; then echo 'Choose a fresh studio path.' >&2; exit 1; fi
if [[ "$target" != studio ]]; then
 for d in "${dirs[@]}"; do
  [[ ! -e "$d/3d-cgi-animation" && ! -L "$d/3d-cgi-animation" ]] || { echo "Existing skill at $d/3d-cgi-animation"; exit 1; }
 done
fi
py="${PYTHON:-python3.12}"
for bin in "$py" ffmpeg ffprobe curl node npm; do command -v "$bin" >/dev/null || { echo "Missing $bin"; exit 1; }; done
node -e 'if(Number(process.versions.node.split(".")[0])<20) process.exit(1)' || { echo "Node 20+ required"; exit 1; }
mkdir -p "$(dirname "$studio")"; mkdir "$studio"
cp -R "$root"/{agents,assets,references,scripts,SKILL.md,LICENSE,NOTICE,README.md,package.json,package-lock.json} "$studio/"
cd "$studio"
bash scripts/setup.sh
if [[ "$target" != studio ]]; then
 for d in "${dirs[@]}"; do
  dest="$d/3d-cgi-animation"
  mkdir -p "$d"; mkdir "$dest"
  cp -R agents references SKILL.md "$dest/"
  printf '\n## Installed studio\n\nRun the CLI from `%s` using `bash scripts/local.sh projects/NAME`. Read and copy the assets from that studio.\n' "$studio" >> "$dest/SKILL.md"
 done
fi
echo "Ready in $studio. Open it in your agent, then run bash scripts/local.sh projects/knock"
