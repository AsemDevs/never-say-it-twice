#!/bin/sh
# never-say-it-twice launcher (DECISIONS §17): `sh run.sh <Event>`, with the hook's JSON on stdin.
#
# Checks for a working python3 with a timed `python3 -c ''` (macOS has no `timeout` command), then hands stdin to
# nsit/main.py. A missing, broken or hanging python3 makes the plugin step aside. Whatever happens, this exits 0,
# so the plugin never blocks a prompt or a stop: the documented exit-0 step-aside (DECISIONS §17).
# NSIT_PYTHON_CHECK_SECONDS overrides the check's limit: 1 to 9 seconds, under hooks.json's 10 s timeout.
# Anything else means the default, 3.

case "$0" in
  */*) here="${0%/*}" ;;
  *) here=. ;;
esac

limit="${NSIT_PYTHON_CHECK_SECONDS:-3}"
case "$limit" in
  [1-9]) ;;
  *) limit=3 ;;
esac

command -v python3 >/dev/null 2>&1 || exit 0

python_works() {
  # The check never reads the hook's stdin. The killer's output goes to /dev/null, or its leftover `sleep` would
  # hold the hook's stdout open.
  python3 -I -c '' </dev/null >/dev/null 2>&1 &
  pid=$!
  ( sleep "$limit"; kill -9 "$pid" ) </dev/null >/dev/null 2>&1 &
  killer=$!
  wait "$pid"
  status=$?
  kill "$killer"
  return "$status"
}

# In a subshell with stderr dropped, so the shell's "Killed: 9" line for a hanging python3 never shows.
( python_works ) 2>/dev/null || exit 0

# -I: no PYTHONPATH, user site or script folder on sys.path, so a project's json.py or nsit/ can't load.
# -B: no __pycache__ written into the plugin.
python3 -I -B "$here/nsit/main.py" "$@"
exit 0
