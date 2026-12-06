"""Run the shared specification validator against invented handoff manifests."""
import importlib.util
import json
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / "app-starter-template" / "scripts" / "validate-spec.py"
spec = importlib.util.spec_from_file_location("validate_spec", path)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

with TemporaryDirectory() as temporary:
    root = Path(temporary)
    project = {"name": "Synthetic handoff", "slug": "synthetic-handoff"}
    for relative in validator.REQUIRED_PATHS:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("# Synthetic placeholder\n")
    build = root / "docs/delivery/build-manifest.json"
    manifest = root / "spec-repo.json"
    build.write_text(json.dumps({"tasks": [{"id": "fixture-task"}]}))
    manifest.write_text(json.dumps({"project": project, "repository_mode": "split_repo", "spec_status": "ready_to_build"}))
    with patch.object(validator, "ROOT", root), patch.object(validator, "MANIFEST", manifest), patch("sys.argv", [str(path), "--ready"]):
        out = StringIO()
        with redirect_stdout(out):
            assert validator.main() == 1
        assert "production.repository is required" in out.getvalue()
        manifest.write_text(json.dumps({
            "project": project,
            "repository_mode": "split_repo",
            "spec_status": "ready_to_build",
            "production": {"repository": "synthetic/example"},
        }))
        assert validator.main() == 0
    print("Synthetic handoff checks passed.")
