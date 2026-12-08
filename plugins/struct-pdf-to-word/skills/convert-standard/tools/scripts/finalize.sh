#!/bin/zsh
# usage: finalize.sh in.docx out.docx out.pdf  — Word updates the TOC, saves the docx and exports the PDF.
# A document without a TOC (the folder-access probe the Coordinator runs at the start) is saved and
# exported only.
#
# Word works on a copy in $WORD_DIR (default: the work folder).  The copy has a name unique to this
# run, so two runs (two work folders, two sessions) never close each other's document.
# If Word does not finish within $FINALIZE_TIMEOUT seconds (default 300) the script stops with
# exit code 2 instead of hanging.  The usual cause is a dialog Word keeps open and waits on, above
# all "Grant File Access" the first time Word saves into a folder.
W="${WORD_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
LIMIT="${FINALIZE_TIMEOUT:-300}"
if [[ $# -ne 3 ]]; then
  echo "usage: finalize.sh in.docx out.docx out.pdf" >&2; exit 1
fi
if [[ ! -d "/Applications/Microsoft Word.app" ]]; then
  echo "finalize.sh: Microsoft Word is not installed in /Applications" >&2; exit 1
fi
if [[ ! -f "$1" ]]; then
  echo "finalize.sh: $1 not found" >&2; exit 1
fi
N="_f_$$"
cp "$1" "$W/$N.docx" || exit 1
rm -f "$W/$N.pdf"
LOG="$W/$N.log"
osascript -e "
with timeout of $LIMIT seconds
tell application \"Microsoft Word\"
  open POSIX file \"$W/$N.docx\"
  set n to 0
  repeat while (name of documents) does not contain \"$N.docx\" and n < 180
    delay 1
    set n to n + 1
  end repeat
  set d to document \"$N.docx\"
  if (count of tables of contents of d) > 0 then update (table of contents 1 of d)
  save d
  save as d file name \"$W/$N.pdf\" file format format PDF
  close document \"$N.docx\" saving no
end tell
end timeout" >"$LOG" 2>&1 &
PID=$!
t=0
while kill -0 $PID 2>/dev/null; do
  if (( t >= LIMIT )); then
    kill $PID 2>/dev/null
    cat >&2 <<EOF
finalize.sh: Word did not finish within $LIMIT s; stopped.
Most likely Word is showing a dialog and waiting for you:
  - "Grant File Access" / "Additional permissions are required" for
      $W
    switch to Word, click "Select…" or "Grant Access" and allow that folder;
  - or another dialog (file in use, recovered documents, sign-in): close it.
Then run finalize.sh again.  Word may still have $N.docx open: close it without saving.
To make Word work in a folder it can already write to, set WORD_DIR to that folder.
EOF
    rm -f "$LOG"
    exit 2
  fi
  sleep 1
  (( t++ ))
done
wait $PID
RC=$?
if (( RC != 0 )) || [[ ! -f "$W/$N.pdf" ]]; then
  echo "finalize.sh: Word failed (exit $RC):" >&2
  cat "$LOG" >&2
  if grep -q -- "-1712\|timed out" "$LOG"; then
    echo "An AppleEvent timed out: Word is probably waiting on a dialog (\"Grant File Access\"?). Answer it and run again." >&2
  fi
  rm -f "$LOG"
  echo "If Word still has $N.docx open, close it without saving; then delete $W/$N.docx." >&2
  exit 1
fi
rm -f "$LOG"
cp "$W/$N.docx" "$2" && mv "$W/$N.pdf" "$3" && rm -f "$W/$N.docx"
