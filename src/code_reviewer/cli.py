"""CLI entry point for the code reviewer."""

from __future__ import annotations

import argparse
import json
import sys

from code_reviewer.llm import MimoLLMClient
from code_reviewer.pipeline import ReviewPipeline


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="code-reviewer",
        description="Multi-agent code review system powered by MIMO API",
    )
    parser.add_argument(
        "--path", required=True,
        help="Path to a Python file or directory to review",
    )
    parser.add_argument(
        "--output", default="generated/review_output",
        help="Output directory for reports (default: generated/review_output)",
    )
    parser.add_argument(
        "--title", default=None,
        help="Custom title for the review report",
    )

    args = parser.parse_args(argv)

    client = MimoLLMClient()
    pipeline = ReviewPipeline(client)

    mode = "AI-enhanced (MIMO API)" if client.is_configured else "Local (no API key)"
    print(f"Code Reviewer v0.1.0 — Mode: {mode}")
    print(f"Scanning: {args.path}")
    print()

    result = pipeline.run(args.path, args.output, args.title)

    if "error" in result:
        print(f"Error: {result['error']}", file=sys.stderr)
        sys.exit(1)

    print(f"Score: {result['score']}/100")
    print(f"Files reviewed: {result['files_reviewed']}")
    print(f"Issues found: {result['total_issues']}")
    print(f"AI review: {'Yes' if result['ai_used'] else 'No (set MIMO_API_KEY to enable)'}")
    print(f"Reports written to: {result['output_dir']}/")
    print()
    print("Output JSON:")
    print(json.dumps(result, indent=2, ensure_ascii=False))

    sys.exit(0 if result["score"] >= 60 else 1)


if __name__ == "__main__":
    main()
