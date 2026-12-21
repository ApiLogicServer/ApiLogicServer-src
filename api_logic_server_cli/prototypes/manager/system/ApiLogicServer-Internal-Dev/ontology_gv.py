"""
ontology_gv.py - moved. The generator now lives in each project: <project>/docs/generators/ontology_gv.py

This stub keeps the old command working, from the Manager root:
    python system/ApiLogicServer-Internal-Dev/ontology_gv.py <project> [arguments]
It runs the project's own generator, or, for a project created before Dec 2026 (no docs/generators/),
the one in the installed GenAI-Logic package.
"""
import importlib.util
import sys
from pathlib import Path


def load_generator(project_dir: Path):
    path = project_dir / "docs" / "generators" / "ontology_gv.py"
    if not path.is_file():
        import api_logic_server_cli
        path = Path(api_logic_server_cli.__file__).parent / "prototypes" / "base" / "docs" / "generators" / "ontology_gv.py"
    spec = importlib.util.spec_from_file_location("ontology_gv", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    project_dir = (Path.cwd() / sys.argv[1]).resolve()
    print(f"note: ontology_gv.py has moved to <project>/docs/generators/ - next time run: python {sys.argv[1]}/docs/generators/ontology_gv.py")
    gen = load_generator(project_dir)
    gen.generate(project_dir.name, do_validate="--no-validate" not in sys.argv, manager_root=project_dir.parent)
