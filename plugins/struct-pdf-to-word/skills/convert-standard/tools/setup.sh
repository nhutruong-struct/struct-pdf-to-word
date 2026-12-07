#!/bin/zsh
# Create the work folder for one standard: setup.sh <file.pdf> <work folder>
# Safe to rerun: refreshes scripts/ and the qa/*.py tools from the plugin, never touches ex/, standard.json,
# HANDOFF.md or the data in qa/ (review_conclusions.tsv, out/, sheets).
set -e
PDF="$1"; WORK="$2"
HERE="$(cd "$(dirname "$0")" && pwd)"
if [[ -z "$PDF" || -z "$WORK" ]]; then echo "Usage: setup.sh <file.pdf> <work folder>"; exit 2; fi
if [[ ! -f "$PDF" ]]; then echo "PDF not found: $PDF"; exit 1; fi
mkdir -p "$WORK"
WORK="$(cd "$WORK" && pwd)"
if [[ -f "$WORK/src.pdf" ]] && ! cmp -s "$PDF" "$WORK/src.pdf"; then
  echo "The work folder already has a different src.pdf. Use another folder."; exit 1
fi
cp "$PDF" "$WORK/src.pdf"
rm -rf "$WORK/scripts"
cp -R "$HERE/scripts" "$WORK/"
# qa/ also holds work data (review_conclusions.tsv, out/, sheets): replace only the tools
mkdir -p "$WORK/qa"
rm -f "$WORK"/qa/*.py(N)
cp "$HERE"/qa/*.py "$WORK/qa/"
[[ -f "$WORK/standard.json" ]] || cp "$HERE/templates/standard.json" "$WORK/standard.json"
[[ -f "$WORK/HANDOFF.md" ]] || cp "$HERE/templates/HANDOFF.md" "$WORK/HANDOFF.md"

XSL="/Applications/Microsoft Word.app/Contents/Resources/mathml2omml.xsl"
if [[ ! -f "$XSL" ]]; then
  echo "WARNING: Microsoft Word not found ($XSL). Word is needed to convert equations and export the PDF."
fi
if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
  echo "Python 3.9 or later (python3) is required."; exit 1
fi
[[ -x "$WORK/venv/bin/python" ]] || python3 -m venv "$WORK/venv"
"$WORK/venv/bin/pip" install -q --disable-pip-version-check -r "$HERE/requirements.txt"
"$WORK/venv/bin/python" - "$WORK/src.pdf" <<'PY'
import sys, fitz
d = fitz.open(sys.argv[1])
chars = [len(p.get_text().strip()) for p in d]
body = sorted(chars)[len(chars) // 2]
print(f"PDF: {len(d)} pages, median {body} characters/page")
if body < 200:
    print("WARNING: the PDF has almost no text layer (a scan?). This workflow needs a PDF with a text layer.")
PY
echo "Done: $WORK"
