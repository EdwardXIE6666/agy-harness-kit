"""Initialize a 30-second project harness (AGENTS.md, PROJECT_MAP.md, scripts/verify_receipt.py, optional safe --git)."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys

DEFAULT_GITIGNORE = "\n".join([
    ".env",
    ".env.*",
    "*.key",
    "*.pem",
    "*.pfx",
    "*.p12",
    "__pycache__/",
    ".pytest_cache/",
    "node_modules/",
    "dist/",
    "build/",
    ".vs/",
    "bin/",
    "obj/",
    "",
])

SKIP_WALK_DIRS = {".git", "node_modules", "__pycache__", ".pytest_cache", "dist", "build", ".venv"}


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


def find_nested_git(root: pathlib.Path) -> list[str]:
    """Detect child .git repos so --git never initializes a parent repo over existing sub-repos."""
    hits: list[str] = []
    for dirpath, dirnames, _filenames in os.walk(root, followlinks=False):
        cur = pathlib.Path(dirpath)
        if cur != root and (".git" in dirnames or (cur / ".git").is_file()):
            hits.append(str(cur.relative_to(root)).replace("\\", "/"))
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP_WALK_DIRS]
    return sorted(hits)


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
    parser.add_argument("--git", action="store_true", help="Safely initialize git repo + secret-safe .gitignore")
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

    if args.git:
        if (target / ".git").exists():
            print(f"[SKIPPED] .git already exists in {target}")
        else:
            nested = find_nested_git(target)
            if nested:
                print(f"[BLOCKED] Refused --git: nested git repos found: {nested}", file=sys.stderr)
                return 2
            gi_status = write_if_allowed(target / ".gitignore", DEFAULT_GITIGNORE, force=False)
            print(f"[{gi_status}] {target / '.gitignore'}")
            proc = subprocess.run(["git", "init"], cwd=str(target), capture_output=True, text=True)
            if proc.returncode != 0:
                print(f"[ERROR] git init failed: {proc.stderr.strip()}", file=sys.stderr)
                return proc.returncode
            print(f"[GIT_INIT] Initialized git repo in {target}")

    print(f"DETECTED_COMMANDS ({len(cmds)}): {cmds}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
