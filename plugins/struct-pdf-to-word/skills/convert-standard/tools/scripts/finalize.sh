#!/bin/zsh
# usage: finalize.sh in.docx out.docx out.pdf  — Word updates the TOC, saves docx in place + pdf
W="${WORD_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cp "$1" "$W/_f.docx"; rm -f "$W/_f.pdf"
osascript -e "
with timeout of 600 seconds
tell application \"Microsoft Word\"
  open POSIX file \"$W/_f.docx\"
  set n to 0
  repeat while (name of documents) does not contain \"_f.docx\" and n < 180
    delay 1
    set n to n + 1
  end repeat
  set d to document \"_f.docx\"
  update (table of contents 1 of d)
  save d
  save as d file name \"$W/_f.pdf\" file format format PDF
  close document \"_f.docx\" saving no
end tell
end timeout"
sleep 1; cp "$W/_f.docx" "$2"; mv "$W/_f.pdf" "$3" && rm -f "$W/_f.docx" "$W/_g.docx"
