import re


def simulate(run):
    return re.findall(r"^ROW (\S+)", run("vvp", "sim"), re.M)
