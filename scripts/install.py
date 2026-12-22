#!/usr/bin/env python3
"""Zero-dependency cross-host installer for agy-harness-kit (v2.5.0).

Supports targets: claude-code, cursor, codex, antigravity.
Uses managed HTML fences and non-destructive JSON hook merging with clean manifest-based uninstall.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import sys
from typing import Any

VERSION = "2.5.0"
REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST_NAME = ".agy-harness-manifest.json"
FENCE_START = "<!-- AGY-HARNESS-KIT:START -->"
FENCE_END = "<!-- AGY-HARNESS-KIT:END -->"
HOOK_MARKER = "agy_claude_hook.mjs"
HOOK_CMD = "node .claude/hooks/agy_claude_hook.mjs"

FRONTMATTER_RE = re.compile(r"^---\r?\n.*?\r?\n---\r?\n*", re.DOTALL)
FENCE_BLOCK_RE = re.compile(
    re.escape(FENCE_START) + r".*?" + re.escape(FENCE_END),
    re.DOTALL,
)


def strip_frontmatter(text: str) -> str:
    return FRONTMATTER_RE.sub("", text, count=1).strip()


def read_text(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8")


def build_combined_rules_body(skill_prefix: str = "skills") -> str:
    agents_body = strip_frontmatter(read_text(REPO_ROOT / "rules" / "AGENTS.md"))
    routing_body = strip_frontmatter(read_text(REPO_ROOT / "rules" / "coding-executor.md"))
    if skill_prefix != "skills":
        agents_body = agents_body.replace("skills/prompt-architect/", f"{skill_prefix}/prompt-architect/")
        agents_body = agents_body.replace("skills/colab-offload/", f"{skill_prefix}/colab-offload/")
    return f"{FENCE_START}\n{agents_body}\n\n---\n\n{routing_body}\n{FENCE_END}"


def build_cursor_mdc(description: str, always_apply: bool, body: str, quote_desc: bool = False) -> str:
    desc_val = f'"{description}"' if quote_desc else description
    apply_val = "true" if always_apply else "false"
    return f"---\ndescription: {desc_val}\nalwaysApply: {apply_val}\n---\n\n{body.strip()}\n"


def build_cursor_prompt_architect_body() -> str:
    body = strip_frontmatter(read_text(REPO_ROOT / "skills" / "prompt-architect" / "SKILL.md"))
    body = body.replace("[schemas.md](schemas.md)", "[schemas.md](.cursor/skills/prompt-architect/schemas.md)")
    body = body.replace("`schemas.md`", "`.cursor/skills/prompt-architect/schemas.md`")
    return body


def upsert_fenced_markdown(
    target_path: pathlib.Path,
    fenced_block: str,
    dry_run: bool,
    prior_meta: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], str]:
    existed_before = target_path.exists()
    existing = read_text(target_path) if existed_before else ""

    if prior_meta is not None:
        meta = dict(prior_meta)
    else:
        meta = {
            "path": target_path.name,
            "created_by_install": not existed_before,
            "had_trailing_newline": existing.endswith("\n") if existed_before else True,
        }

    if FENCE_BLOCK_RE.search(existing):
        new_text = FENCE_BLOCK_RE.sub(lambda _: fenced_block, existing, count=1)
        action = "UPDATE"
    elif existing:
        sep = "\n" if existing.endswith("\n") else "\n\n"
        new_text = f"{existing}{sep}{fenced_block}\n"
        action = "APPEND"
    else:
        new_text = f"{fenced_block}\n"
        action = "CREATE"

    if not dry_run:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(new_text, encoding="utf-8", newline="\n")

    return meta, action


def remove_fenced_markdown(dest: pathlib.Path, meta: dict[str, Any], dry_run: bool) -> str:
    target_path = dest / meta["path"]
    if not target_path.exists():
        return f"SKIP (missing): {meta['path']}"

    text = read_text(target_path)
    if not FENCE_BLOCK_RE.search(text):
        return f"SKIP (no managed block): {meta['path']}"

    # Remove the fenced block along with separator newlines introduced during install.
    cleaned = re.sub(
        r"(?:\r?\n)*" + re.escape(FENCE_START) + r".*?" + re.escape(FENCE_END) + r"(?:\r?\n)*",
        "\n",
        text,
        count=1,
        flags=re.DOTALL,
    )

    if meta.get("created_by_install") and not cleaned.strip():
        if not dry_run:
            target_path.unlink()
        return f"DELETE: {meta['path']}"

    cleaned = cleaned.rstrip("\r\n")
    if cleaned and meta.get("had_trailing_newline", True):
        cleaned += "\n"

    if not dry_run:
        target_path.write_text(cleaned, encoding="utf-8", newline="\n")
    return f"RESTORE: {meta['path']}"


def _group_has_our_hook(group: Any) -> bool:
    if not isinstance(group, dict):
        return False
    hooks = group.get("hooks")
    if not isinstance(hooks, list):
        return False
    for item in hooks:
        if isinstance(item, dict) and HOOK_MARKER in str(item.get("command", "")):
            return True
    return False


def _desired_claude_hooks() -> dict[str, dict[str, Any]]:
    return {
        "SessionStart": {
            "matcher": "startup|resume",
            "hooks": [
                {
                    "type": "command",
                    "command": HOOK_CMD,
                    "timeout": 5,
                }
            ],
        },
        "PreToolUse": {
            "matcher": "Bash",
            "hooks": [
                {
                    "type": "command",
                    "command": HOOK_CMD,
                    "timeout": 5,
                }
            ],
        },
    }


def merge_claude_settings(
    settings_path: pathlib.Path,
    dry_run: bool,
    prior_meta: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], str]:
    existed_before = settings_path.exists()
    data: dict[str, Any] = {}
    if existed_before:
        raw = read_text(settings_path).strip()
        if raw:
            parsed = json.loads(raw)
            if not isinstance(parsed, dict):
                raise ValueError(f"{settings_path} must contain a JSON object")
            data = parsed

    if prior_meta is not None:
        meta = dict(prior_meta)
    else:
        meta = {
            "path": ".claude/settings.json",
            "created_by_install": not existed_before,
            "had_hooks_key": "hooks" in data,
        }

    hooks_obj = data.get("hooks")
    if not isinstance(hooks_obj, dict):
        hooks_obj = {}
        data["hooks"] = hooks_obj

    for event_name, desired_group in _desired_claude_hooks().items():
        event_list = hooks_obj.get(event_name)
        if not isinstance(event_list, list):
            event_list = []
            hooks_obj[event_name] = event_list

        replaced = False
        for idx, group in enumerate(event_list):
            if _group_has_our_hook(group):
                event_list[idx] = desired_group
                replaced = True
                break
        if not replaced:
            event_list.append(desired_group)

    if not dry_run:
        settings_path.parent.mkdir(parents=True, exist_ok=True)
        settings_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")

    return meta, ("MERGE" if existed_before else "CREATE")


def revert_claude_settings(dest: pathlib.Path, meta: dict[str, Any], dry_run: bool) -> str:
    settings_path = dest / meta["path"]
    if not settings_path.exists():
        return f"SKIP (missing): {meta['path']}"

    raw = read_text(settings_path).strip()
    data = json.loads(raw) if raw else {}
    if not isinstance(data, dict):
        return f"SKIP (invalid JSON): {meta['path']}"

    hooks_obj = data.get("hooks")
    if isinstance(hooks_obj, dict):
        for event_name in list(hooks_obj.keys()):
            groups = hooks_obj.get(event_name)
            if not isinstance(groups, list):
                continue
            new_groups = []
            for group in groups:
                if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
                    new_groups.append(group)
                    continue
                orig_hooks = group["hooks"]
                filtered_hooks = [
                    h
                    for h in orig_hooks
                    if not (isinstance(h, dict) and HOOK_MARKER in str(h.get("command", "")))
                ]
                if len(filtered_hooks) != len(orig_hooks):
                    if filtered_hooks:
                        updated_group = dict(group)
                        updated_group["hooks"] = filtered_hooks
                        new_groups.append(updated_group)
                else:
                    new_groups.append(group)
            if new_groups:
                hooks_obj[event_name] = new_groups
            elif event_name in ("SessionStart", "PreToolUse"):
                del hooks_obj[event_name]

        if not hooks_obj and not meta.get("had_hooks_key", False):
            del data["hooks"]

    if meta.get("created_by_install") and not data:
        if not dry_run:
            settings_path.unlink()
        return f"DELETE: {meta['path']}"

    if not dry_run:
        settings_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    return f"RESTORE: {meta['path']}"


def collect_dir_copies(src_dir: pathlib.Path, dst_rel_dir: str) -> list[tuple[pathlib.Path, str]]:
    pairs: list[tuple[pathlib.Path, str]] = []
    for src_file in sorted(src_dir.rglob("*")):
        if src_file.is_file():
            rel = src_file.relative_to(src_dir).as_posix()
            pairs.append((src_file, f"{dst_rel_dir.rstrip('/')}/{rel}"))
    return pairs


def collect_colab_copies(skills_dst: str, scripts_dst: str) -> list[tuple[pathlib.Path, str]]:
    pairs = collect_dir_copies(REPO_ROOT / "skills" / "colab-offload", skills_dst)
    for src_file in sorted((REPO_ROOT / "scripts").glob("colab_*.py")):
        if src_file.is_file():
            pairs.append((src_file, f"{scripts_dst.rstrip('/')}/{src_file.name}"))
    return pairs


def prune_empty_parents(path: pathlib.Path, stop_at: pathlib.Path) -> None:
    cur = path.parent
    stop_resolved = stop_at.resolve()
    while cur.resolve() != stop_resolved and stop_resolved in cur.resolve().parents:
        try:
            cur.rmdir()
        except OSError:
            break
        cur = cur.parent


def load_existing_manifest(dest: pathlib.Path) -> dict[str, Any] | None:
    manifest_path = dest / MANIFEST_NAME
    if not manifest_path.is_file():
        return None
    try:
        data = json.loads(read_text(manifest_path))
        return data if isinstance(data, dict) else None
    except (OSError, json.JSONDecodeError):
        return None


def run_install(target: str, dest: pathlib.Path, with_colab: bool, dry_run: bool) -> int:
    actions: list[str] = []
    file_copies: list[tuple[pathlib.Path, str]] = []
    generated_files: list[tuple[str, str]] = []
    managed_markdown: list[dict[str, Any]] = []
    managed_settings: dict[str, Any] | None = None

    existing_manifest = load_existing_manifest(dest)
    prior_md_map: dict[str, dict[str, Any]] = {}
    prior_settings_meta: dict[str, Any] | None = None
    if existing_manifest and existing_manifest.get("target") == target:
        for entry in existing_manifest.get("managed_markdown", []):
            if isinstance(entry, dict) and "path" in entry:
                prior_md_map[entry["path"]] = entry
        if isinstance(existing_manifest.get("managed_settings"), dict):
            prior_settings_meta = existing_manifest["managed_settings"]

    if target == "claude-code":
        fenced = build_combined_rules_body(".claude/skills")
        md_meta, md_act = upsert_fenced_markdown(
            dest / "CLAUDE.md", fenced, dry_run, prior_md_map.get("CLAUDE.md")
        )
        managed_markdown.append(md_meta)
        actions.append(f"{md_act}: CLAUDE.md")

        file_copies.extend(collect_dir_copies(REPO_ROOT / "skills" / "prompt-architect", ".claude/skills/prompt-architect"))
        file_copies.append((REPO_ROOT / "scripts" / "claude_code_hook.mjs", ".claude/hooks/agy_claude_hook.mjs"))
        if with_colab:
            file_copies.extend(collect_colab_copies(".claude/skills/colab-offload", ".claude/scripts"))

        settings_meta, settings_act = merge_claude_settings(
            dest / ".claude" / "settings.json", dry_run, prior_settings_meta
        )
        managed_settings = settings_meta
        actions.append(f"{settings_act}: .claude/settings.json")

    elif target == "cursor":
        agents_body = strip_frontmatter(read_text(REPO_ROOT / "rules" / "AGENTS.md"))
        routing_body = strip_frontmatter(read_text(REPO_ROOT / "rules" / "coding-executor.md"))
        pa_body = build_cursor_prompt_architect_body()

        generated_files.append(
            (
                ".cursor/rules/agy-core.mdc",
                build_cursor_mdc("Core agent harness rules (SSOT)", True, agents_body),
            )
        )
        generated_files.append(
            (
                ".cursor/rules/agy-routing.mdc",
                build_cursor_mdc("Coding execution routing rules", True, routing_body),
            )
        )
        generated_files.append(
            (
                ".cursor/rules/agy-prompt-architect.mdc",
                build_cursor_mdc(
                    "Compile plain-language goals into conditional proof-first Master Specs before coding",
                    False,
                    pa_body,
                    quote_desc=True,
                ),
            )
        )
        file_copies.extend(collect_dir_copies(REPO_ROOT / "skills" / "prompt-architect", ".cursor/skills/prompt-architect"))
        if with_colab:
            file_copies.extend(collect_colab_copies(".cursor/skills/colab-offload", ".cursor/scripts"))

    elif target == "codex":
        fenced = build_combined_rules_body(".agents/skills")
        md_meta, md_act = upsert_fenced_markdown(
            dest / "AGENTS.md", fenced, dry_run, prior_md_map.get("AGENTS.md")
        )
        managed_markdown.append(md_meta)
        actions.append(f"{md_act}: AGENTS.md")

        file_copies.extend(collect_dir_copies(REPO_ROOT / "skills" / "prompt-architect", ".agents/skills/prompt-architect"))
        if with_colab:
            file_copies.extend(collect_colab_copies(".agents/skills/colab-offload", ".agents/scripts"))

    elif target == "antigravity":
        file_copies.extend(collect_dir_copies(REPO_ROOT / "rules", "rules"))
        file_copies.extend(collect_dir_copies(REPO_ROOT / "skills" / "prompt-architect", "skills/prompt-architect"))
        file_copies.append((REPO_ROOT / "hooks" / "hooks.json", "hooks/hooks.json"))
        file_copies.append((REPO_ROOT / "scripts" / "harness_guard_hook.mjs", "scripts/harness_guard_hook.mjs"))
        file_copies.append((REPO_ROOT / "scripts" / "handoff_new_chat.py", "scripts/handoff_new_chat.py"))
        if with_colab:
            file_copies.extend(collect_colab_copies("skills/colab-offload", "scripts"))

    installed_rel_files: list[str] = []
    for src_path, dst_rel in file_copies:
        dst_path = dest / dst_rel
        actions.append(f"COPY: {dst_rel}")
        installed_rel_files.append(dst_rel)
        if not dry_run:
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            if src_path.resolve() != dst_path.resolve():
                shutil.copy2(src_path, dst_path)

    for dst_rel, content in generated_files:
        dst_path = dest / dst_rel
        actions.append(f"WRITE: {dst_rel}")
        installed_rel_files.append(dst_rel)
        if not dry_run:
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            dst_path.write_text(content, encoding="utf-8", newline="\n")

    manifest = {
        "version": VERSION,
        "target": target,
        "with_colab": with_colab,
        "files": sorted(set(installed_rel_files)),
        "managed_markdown": managed_markdown,
        "managed_settings": managed_settings,
    }

    if not dry_run:
        dest.mkdir(parents=True, exist_ok=True)
        (dest / MANIFEST_NAME).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
        actions.append(f"WRITE: {MANIFEST_NAME}")
    else:
        actions.append(f"WOULD WRITE: {MANIFEST_NAME}")

    prefix = "[DRY-RUN] " if dry_run else ""
    print(f"{prefix}agy-harness-kit v{VERSION} install -> target={target} dest={dest.as_posix()}")
    for item in actions:
        print(f"  {prefix}{item}")
    print("DRY_RUN_OK" if dry_run else "INSTALL_OK")
    return 0


def run_uninstall(dest: pathlib.Path, dry_run: bool) -> int:
    manifest = load_existing_manifest(dest)
    if not manifest:
        print(f"ERROR: manifest {MANIFEST_NAME} not found in {dest.as_posix()}", file=sys.stderr)
        return 1

    actions: list[str] = []
    pruned_candidates: list[pathlib.Path] = []

    for rel_path in manifest.get("files", []):
        file_path = dest / rel_path
        if file_path.exists():
            actions.append(f"DELETE: {rel_path}")
            if not dry_run:
                file_path.unlink()
                pruned_candidates.append(file_path)
        else:
            actions.append(f"SKIP (missing): {rel_path}")

    for md_meta in manifest.get("managed_markdown", []):
        if isinstance(md_meta, dict) and "path" in md_meta:
            actions.append(remove_fenced_markdown(dest, md_meta, dry_run))

    settings_meta = manifest.get("managed_settings")
    if isinstance(settings_meta, dict) and "path" in settings_meta:
        actions.append(revert_claude_settings(dest, settings_meta, dry_run))
        pruned_candidates.append(dest / settings_meta["path"])

    manifest_path = dest / MANIFEST_NAME
    actions.append(f"DELETE: {MANIFEST_NAME}")
    if not dry_run and manifest_path.exists():
        manifest_path.unlink()

    if not dry_run:
        for cand in pruned_candidates:
            prune_empty_parents(cand, dest)

    prefix = "[DRY-RUN] " if dry_run else ""
    print(f"{prefix}agy-harness-kit v{VERSION} uninstall -> target={manifest.get('target')} dest={dest.as_posix()}")
    for item in actions:
        print(f"  {prefix}{item}")
    print("DRY_RUN_OK" if dry_run else "UNINSTALL_OK")
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Cross-host installer for agy-harness-kit")
    parser.add_argument(
        "--target",
        choices=["claude-code", "cursor", "codex", "antigravity"],
        help="Target AI coding host (required for install; optional for --uninstall)",
    )
    parser.add_argument(
        "--dest",
        default=".",
        help="Destination workspace directory (default: current directory)",
    )
    parser.add_argument(
        "--with-colab",
        action="store_true",
        help="Also install optional colab-offload skill and scripts",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned actions without writing any files",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Cleanly revert installation using .agy-harness-manifest.json",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    dest = pathlib.Path(args.dest).resolve()
    if args.uninstall:
        return run_uninstall(dest, args.dry_run)
    if not args.target:
        print("ERROR: --target is required unless --uninstall is specified", file=sys.stderr)
        return 2
    return run_install(args.target, dest, args.with_colab, args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
