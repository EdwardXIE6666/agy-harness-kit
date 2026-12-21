#!/usr/bin/env python3
"""Cross-platform conversation handoff helper using Antigravity's local ConversationService API."""

import argparse
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request


def read_summary(summary: str, summary_file: str) -> str:
    if summary_file:
        p = pathlib.Path(summary_file)
        if not p.is_file():
            raise FileNotFoundError(f"Summary file not found: {summary_file}")
        text = p.read_text(encoding="utf-8").strip()
    else:
        text = (summary or "").strip()
    if not text:
        raise ValueError("Either --summary or --summary-file with non-empty text is required.")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a clean continuation conversation with handoff summary.")
    parser.add_argument("--title", required=True, help="Short title for the continuation conversation.")
    parser.add_argument("--summary", default="", help="Compact 3-line handoff summary.")
    parser.add_argument("--summary-file", default="", help="Optional UTF-8 file containing the handoff summary.")
    parser.add_argument("--model", default="", help="Optional model tier alias or ID (default: empty = inherit current model, no silent downgrade).")
    parser.add_argument("--dry-run", action="store_true", help="Print request URI and UTF-8 JSON payload without calling API.")
    args = parser.parse_args()

    try:
        summary_text = read_summary(args.summary, args.summary_file)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS") or "localhost:5387"
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "")
    parent_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or "unknown"
    project_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "")

    prompt_text = (
        f"[Auto Context Handoff] Previous conversation ID: {parent_id}\n"
        f"{summary_text}\n\n"
        "Confirm in 1-2 concise sentences in the user's language that you have taken over this context "
        "and key file paths, then await the next instruction (execute immediately only if the summary "
        "explicitly specifies an immediate pending step)."
    )

    payload: dict = {
        "title": f"Continue: {args.title}",
        "tags": ["auto-handoff"],
        "prompt": [{"text": prompt_text}],
    }
    if args.model.strip():
        payload["model"] = args.model.strip()
    if project_id and project_id != "outside-of-project":
        payload["projectId"] = project_id

    body_bytes = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    uri = f"http://{addr}/product.v1.ConversationService/CreateConversation"

    if args.dry_run:
        print("DRY_RUN_OK")
        print(f"URI={uri}")
        print("PAYLOAD=" + body_bytes.decode("utf-8"))
        return 0

    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Connect-Protocol-Version": "1",
    }
    if csrf:
        headers["x-antigravity-csrf-token"] = csrf

    req = urllib.request.Request(uri, data=body_bytes, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        print(f"ERROR: CreateConversation failed: {exc}", file=sys.stderr)
        return 1

    new_id = (data.get("conversation") or {}).get("id", "")
    if not new_id:
        print("ERROR: CreateConversation returned no conversation.id", file=sys.stderr)
        return 1

    print(f"CONVERSATION_ID={new_id}")
    print(f"LINK=[Continue: {args.title}](conversation://{new_id})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
