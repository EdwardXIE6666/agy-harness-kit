"""Initialize a 30-second project harness (AGENTS.md, PROJECT_MAP.md, scripts/verify_receipt.py)."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys


def detect_proof_commands(target: pathlib.Path) -> list[str]:
    """Infer baseline proof commands from common project manifest files."""
    cmds: list[str] = []
    pkg = target / "package.json"
    if pkg.exists():
        try:
            scripts = json.loads(pkg.read_text(encoding="utf-8-sig")).get("scripts") or {}
            for name in ("lint", "typecheck", "test", "build"):
                if name in scripts:
                    cmds.append(f"npm run {name}")
        except Exception:
            pass
    if (target / "pyproject.toml").exists() or (target / "pytest.ini").exists():
        cmds.append("pytest -q")
    if (target / "Cargo.toml").exists():
        cmds.append("cargo test --quiet")
    if (target / "go.mod").exists():
        cmds.append("go test ./...")
    return cmds


def write_if_allowed(dest: pathlib.Path, content: str, force: bool) -> str:
    """Write file unless it already exists without --force."""
    if dest.exists() and not force:
        return "SKIPPED"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")
    return "CREATED"


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a minimal project harness.")
    parser.add_argument("target_dir", help="Target project directory")
    parser.add_argument("--force", action="store_true", help="Overwrite existing harness files")
    args = parser.parse_args()

    target = pathlib.Path(args.target_dir).resolve()
    if not target.is_dir():
        print(f"Error: target directory does not exist: {target}", file=sys.stderr)
        return 1

    tmpl_dir = pathlib.Path(__file__).resolve().parent.parent / "templates" / "project"
    cmds = detect_proof_commands(target)
    proof_block = "\n".join(f"- `{c}`" for c in cmds) if cmds else "- `<add lint/test/build command>`"
    default_list = "\n".join(f"    {json.dumps(c)}," for c in cmds) if cmds else "    # Add proof commands here"

    agents_txt = (tmpl_dir / "AGENTS.md").read_text(encoding="utf-8").replace("{{PROOF_COMMANDS}}", proof_block)
    map_txt = (tmpl_dir / "PROJECT_MAP.md").read_text(encoding="utf-8")
    verify_txt = (tmpl_dir / "verify_receipt.py").read_text(encoding="utf-8").replace(
        "    # Auto-populated by init_project_harness.py",
        default_list,
    )

    outputs = [
        (target / "AGENTS.md", agents_txt),
        (target / "PROJECT_MAP.md", map_txt),
        (target / "scripts" / "verify_receipt.py", verify_txt),
    ]
    for dest, text in outputs:
        status = write_if_allowed(dest, text, args.force)
        print(f"[{status}] {dest}")
    print(f"DETECTED_COMMANDS ({len(cmds)}): {cmds}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
