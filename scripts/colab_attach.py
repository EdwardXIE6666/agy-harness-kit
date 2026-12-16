"""Attach an active Colab Web UI runtime to local colab-cli session state."""

from __future__ import annotations

import argparse
import sys
import time
from typing import Iterable, Optional

from colab_cli.client import ListedAssignment
from colab_cli.common import state
from colab_cli.state import SessionState


def _norm_accel(value: str) -> str:
    return value.strip().upper().replace("-", "")


def _filter_assignments(
    assignments: Iterable[ListedAssignment],
    *,
    gpu: Optional[str] = None,
    tpu: Optional[str] = None,
    endpoint: Optional[str] = None,
) -> list[ListedAssignment]:
    """Filter server assignments by endpoint, GPU, or TPU accelerator."""
    items = list(assignments)
    if endpoint:
        items = [a for a in items if a.endpoint == endpoint]
    if gpu:
        target = _norm_accel(gpu)
        items = [
            a
            for a in items
            if a.variant.name == "GPU" and _norm_accel(a.accelerator.value) == target
        ]
    if tpu:
        target = _norm_accel(tpu)
        items = [
            a
            for a in items
            if a.variant.name == "TPU" and _norm_accel(a.accelerator.value) == target
        ]
    return items


def _prefer_unadopted_accelerator(
    matches: list[ListedAssignment], tracked_endpoints: set[str]
) -> list[ListedAssignment]:
    """When unfiltered and ambiguous, prefer unadopted GPU/TPU assignments."""
    if len(matches) <= 1:
        return matches
    unadopted = [a for a in matches if a.endpoint not in tracked_endpoints]
    if unadopted:
        matches = unadopted
    if len(matches) <= 1:
        return matches
    accel = [a for a in matches if a.variant.name != "DEFAULT"]
    return accel if accel else matches


def _format_assignment(a: ListedAssignment, label: str) -> str:
    hw = "CPU" if a.accelerator.value == "NONE" else a.accelerator.value
    return (
        f"[{label}] {a.endpoint} | Hardware: {hw} | "
        f"Shape: {a.machine_shape.name} | Variant: {a.variant.name}"
    )


def _find_matches(args: argparse.Namespace) -> tuple[list[ListedAssignment], dict[str, SessionState]]:
    """Query server assignments and local tracked sessions once."""
    local_sessions = state.store.list()
    name_by_ep = {s.endpoint: s.name for s in local_sessions.values()}
    assignments = state.client.list_assignments()
    matches = _filter_assignments(
        assignments, gpu=args.gpu, tpu=args.tpu, endpoint=args.endpoint
    )
    if not (args.gpu or args.tpu or args.endpoint):
        matches = _prefer_unadopted_accelerator(matches, set(name_by_ep))
    return matches, local_sessions


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="colab-attach",
        description="Adopt a Colab Web UI runtime into colab-cli without calling /tun/m/assign.",
    )
    parser.add_argument(
        "-s", "--session", default="gpu", help="Local session name (default: gpu)"
    )
    parser.add_argument("--gpu", help="Filter by GPU accelerator (T4, L4, G4, A100, H100)")
    parser.add_argument("--tpu", help="Filter by TPU accelerator (V5E1, V6E1)")
    parser.add_argument("--endpoint", help="Match an exact server endpoint ID")
    parser.add_argument(
        "--list", action="store_true", help="List server assignments and exit"
    )
    parser.add_argument(
        "--wait",
        type=int,
        default=0,
        help="Poll up to N seconds for a matching assignment (default: 0)",
    )
    parser.add_argument(
        "--first",
        action="store_true",
        help="Attach the first match if multiple assignments exist",
    )
    parser.add_argument("--config", help="Override local sessions.json path")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.config:
        state.config_path = args.config
        state._store = None

    if args.list:
        local_sessions = state.store.list()
        name_by_ep = {s.endpoint: s.name for s in local_sessions.values()}
        assignments = state.client.list_assignments()
        if not assignments:
            print("[colab-attach] No active assignments found on server.")
            return 0
        for a in assignments:
            print(_format_assignment(a, name_by_ep.get(a.endpoint, "?")))
        return 0

    deadline = time.monotonic() + max(0, args.wait)
    matches, _ = _find_matches(args)
    while not matches and time.monotonic() < deadline:
        time.sleep(2)
        matches, _ = _find_matches(args)

    if not matches:
        print(
            "[colab-attach] No matching active Colab runtime found. "
            "Open https://colab.research.google.com/, select L4/A100/G4, "
            f"click Connect, then re-run: colab-attach -s {args.session}",
            file=sys.stderr,
        )
        return 1

    if len(matches) > 1 and not args.first:
        print(
            "[colab-attach] Multiple active runtimes found; specify --gpu, --tpu, "
            "--endpoint, or --first:",
            file=sys.stderr,
        )
        local_sessions = state.store.list()
        name_by_ep = {s.endpoint: s.name for s in local_sessions.values()}
        for a in matches:
            print("  " + _format_assignment(a, name_by_ep.get(a.endpoint, "?")), file=sys.stderr)
        return 1

    chosen = matches[0]
    session_state = SessionState(
        name=args.session,
        token=chosen.runtime_proxy_info.token,
        url=chosen.runtime_proxy_info.url,
        endpoint=chosen.endpoint,
        token_expires_at=chosen.runtime_proxy_info.expires_at(),
        variant=chosen.variant.name,
        accelerator=chosen.accelerator.value,
        machine_shape=chosen.machine_shape.name,
    )
    state.store.add(session_state)

    if not args.config:
        try:
            state.history.log_event(
                args.session,
                "session_attached",
                {
                    "endpoint": chosen.endpoint,
                    "variant": chosen.variant.name,
                    "accelerator": chosen.accelerator.value,
                    "machine_shape": chosen.machine_shape.name,
                },
            )
        except Exception:
            pass

    hw = "CPU" if chosen.accelerator.value == "NONE" else chosen.accelerator.value
    print(
        f"[colab-attach] Attached session '{args.session}' -> {chosen.endpoint} "
        f"(Hardware: {hw} | Shape: {chosen.machine_shape.name} | Variant: {chosen.variant.name})"
    )
    print(
        f"[colab-attach] Ready: colab exec -s {args.session}, "
        f"colab upload/download -s {args.session}, colab ssh -s {args.session}, "
        f"colab stop -s {args.session}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
