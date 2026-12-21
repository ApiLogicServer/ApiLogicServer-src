"""
Convenience wrapper - generate the logic diagram for this project.
The generator is docs/generators/logic_diagram_gv.py (Dec 2026; it was a Manager tool). This wrapper runs it.

Usage (from anywhere inside the project):
    python docs/training/logic_diagrams/generate_logic_diagram.py              # full diagram
    python docs/training/logic_diagrams/generate_logic_diagram.py check_credit # scoped
    python docs/training/logic_diagrams/generate_logic_diagram.py --each       # one per logic file (use case)
"""
import runpy
import sys
from pathlib import Path

gen = Path(__file__).resolve().parents[2] / "generators" / "logic_diagram_gv.py"   # <project>/docs/generators/
if not gen.exists():
    print(f"ERROR: generator not found at {gen}")
    sys.exit(1)
sys.argv[0] = str(gen)
runpy.run_path(str(gen), run_name="__main__")
