"""Run in the directory with exported design.v and tb.v."""

from subprocess import check_call

check_call(["iverilog", "-Wall", "-g2012", "-s", "tb", "-o", "sim", "tb.v", "design.v"])
