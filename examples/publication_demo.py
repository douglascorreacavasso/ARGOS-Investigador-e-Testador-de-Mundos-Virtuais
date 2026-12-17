"""Run the published core without launching the complete local UI."""
import json
from argos.world import World, Demo
from argos.engine import investigate
from argos.spatial import audit, demo

def main():
    world = World((("S..", "#.G", "..."), ("...", "...", "...")))
    for defect in ("none", "collision"):
        r = investigate(world, lambda: Demo(world, defect), budget=3000, reduce=True)
        print(json.dumps({k:r[k] for k in ("status", "coverage_cells", "coverage_transitions", "findings")}, ensure_ascii=False))
    print(json.dumps(audit(demo(True)), ensure_ascii=False))

if __name__ == "__main__":
    main()
