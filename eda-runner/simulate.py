"""Run after compile.py to produce wave.vcd and ROW samples."""

from subprocess import check_call

check_call(["vvp", "sim"], timeout=10)
