#!/bin/bash
# usage: render.sh FRAMEDIR SHOT... ; skips frames that already exist, so it can be resumed
cd "$(dirname "$0")"; D=$1; shift; for i in "$@"; do python film.py "$i" "$D" all 2>&1 | grep -E "^T|Traceback|Error:"; done
