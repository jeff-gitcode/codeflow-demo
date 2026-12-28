"""CLI entry point for the CodeFlow workflow POC."""

from __future__ import annotations

import argparse
import json

from .demo import EXAMPLE_REQUIREMENT, EXAMPLE_TARGET_PATH, drive_happy_flow
from .engine import WorkflowSession
from .quality import format_quality_coverage, metrics_summary
from .specs import SpecLibrary


def _demo(args: argparse.Namespace) -> int:
    session = WorkflowSession(
        EXAMPLE_REQUIREMENT,
        target_path=EXAMPLE_TARGET_PATH,
        session_id=args.session_id,
        fault=args.fault,
    )
    drive_happy_flow(session, authorization=args.authorization)
    print(
        json.dumps(
            {
                "session_id": session.session_id,
                "status": session.state.value,
                "quality": format_quality_coverage(session),
                "git_authorization": session.git_authorization,
                "metrics": metrics_summary(session),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def _specs(_: argparse.Namespace) -> int:
    library = SpecLibrary()
    print(
        json.dumps(
            {
                "category_counts": library.category_counts(),
                "active": [doc.id for doc in library.active_specs()],
                "pending_empty": [doc.id for doc in library.documents() if not doc.is_active],
            },
            indent=2,
        )
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CodeFlow workflow POC CLI")
    subparsers = parser.add_subparsers(dest="command")
    demo_parser = subparsers.add_parser("demo", help="Run the article-inspired happy-path demo")
    demo_parser.add_argument("--session-id", default="demo-001")
    demo_parser.add_argument("--fault", default=None)
    demo_parser.add_argument(
        "--authorization",
        choices=("authorize_commit", "verify_only"),
        default="authorize_commit",
    )
    demo_parser.set_defaults(func=_demo)
    specs_parser = subparsers.add_parser("specs", help="Inspect the default specification catalog")
    specs_parser.set_defaults(func=_specs)
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 2
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
