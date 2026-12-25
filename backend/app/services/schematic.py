def schematic(run):
    return run("dot", "-Tsvg", "graph.dot")
