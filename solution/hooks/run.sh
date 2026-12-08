#!/bin/sh
# never-say-it-twice launcher (DECISIONS, Hook language): `sh run.sh <Event>`, with the hook's JSON on stdin.
#
# Checks for a working python3, 3.8 or later, with a timed call that prints its version (macOS has no `timeout`
# command), then hands stdin to nsit/main.py. A missing, too old, broken or hanging python3 makes the plugin step
# aside. At session start it then shows one plain line saying the plugin is off and why; the other events stay
# silent. Whatever happens, this exits 0, so the plugin never blocks a prompt or a stop: the documented exit-0
# step-aside (DECISIONS, Hook language).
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

# The one line shown at session start when the plugin is off. Its text is fixed here, with only a checked version
# number in it, so it is always valid JSON.
off() {
  if [ "${1-}" = SessionStart ]; then
    printf '{"systemMessage": "never-say-it-twice is off: %s It needs python3 3.8 or later."}\n' "$2"
  fi
  exit 0
}

command -v python3 >/dev/null 2>&1 || off "${1-}" "python3 was not found."

python_version() {
  # Writes python3's `major.minor` to the file $1. -E -s -S rather than -I: Pythons before 3.4 have no -I and would
  # only fail; -S also keeps a sitecustomize's output out. The check never reads the hook's stdin. Its output goes
  # to a file, not a pipe: a python3 wrapper whose hanging child outlives the killed pid would hold a pipe open past
  # the limit. The killer's output goes to /dev/null for the same reason.
  # The killer ends its own `sleep` when it is told to stop, so no timer outlives the hook call. A stop that comes
  # before the sleep's pid is known is caught by the check after it.
  python3 -E -s -S -c 'import sys; sys.stdout.write("%d.%d" % sys.version_info[:2])' </dev/null >"$1" 2>/dev/null &
  pid=$!
  (
    timer=
    stop=
    trap 'stop=yes; [ -z "$timer" ] || kill "$timer"' TERM
    sleep "$limit" &
    timer=$!
    [ -z "$stop" ] || kill "$timer"
    wait "$timer"
    [ -n "$stop" ] || kill -9 "$pid"
  ) </dev/null >/dev/null 2>&1 &
  killer=$!
  wait "$pid"
  status=$?
  kill "$killer"
  wait "$killer"
  return "$status"
}

failed="python3 failed or hung when checked."
out=$(mktemp 2>/dev/null) || off "${1-}" "$failed"
# In a subshell with stderr dropped, so the shell's "Killed: 9" line for a hanging python3 never shows.
if (python_version "$out") 2>/dev/null; then checked=yes; else checked=no; fi
version=
IFS= read -r version <"$out" 2>/dev/null
rm -f "$out" 2>/dev/null
[ "$checked" = yes ] || off "${1-}" "$failed"
case "$version" in
  [0-9].[0-9] | [0-9].[0-9][0-9] | [0-9][0-9].[0-9] | [0-9][0-9].[0-9][0-9]) ;;
  *) off "${1-}" "$failed" ;;
esac
major="${version%%.*}"
minor="${version#*.}"
if [ "$major" -lt 3 ] || { [ "$major" -eq 3 ] && [ "$minor" -lt 8 ]; }; then
  off "${1-}" "python3 is $version."
fi

# -I: no PYTHONPATH, user site or script folder on sys.path, so a project's json.py or nsit/ can't load.
# -B: no __pycache__ written into the plugin.
python3 -I -B "$here/nsit/main.py" "$@"
exit 0
