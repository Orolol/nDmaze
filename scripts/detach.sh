#!/usr/bin/env bash
# Run a command in its own session, immune to the closing of the launching
# shell or agent session; output goes to LOG. Prints the process id.
#   scripts/detach.sh LOG command args...
# Example: scripts/detach.sh results/my-run.watch.log scripts/run_quests.sh 10 my-run "7300" -- ...
set -u
LOG=$1; shift
setsid nohup "$@" > "$LOG" 2>&1 < /dev/null &
echo $!
