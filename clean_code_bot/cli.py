"""CLI module using argparse for Clean Code Bot."""

import argparse
import sys
from pathlib import Path

from .engine import refactor_file


def build_parser():
    parser = argparse.ArgumentParser(
        prog="clean-code-bot",
        description="Refactor and document Python code using LLM",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s examples/dirty_user_auth.py
  %(prog)s examples/dirty_user_auth.py -o clean_user_auth.py
  %(prog)s examples/dirty_user_auth.py -p openai
  %(prog)s --stdin < examples/dirty_user_auth.py
        """,
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        type=Path,
        help="Path to the input Python file to refactor",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output file path (default: clean_<input_name>.py)",
    )
    parser.add_argument(
        "-p",
        "--provider",
        choices=["openai", "groq"],
        help="LLM provider to use (default: from config or groq)",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read input from standard input instead of file",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.stdin:
        source = sys.stdin.read()
        if not source.strip():
            print("Error: No input received from stdin", file=sys.stderr)
            sys.exit(1)
        from .engine import refactor_from_string

        result, warnings = refactor_from_string(source, provider=args.provider)
        if args.output:
            args.output.write_text(result + "\n", encoding="utf-8")
            print(f"Refactored code written to {args.output}")
        else:
            print(result)
    elif args.input_file:
        if not args.input_file.exists():
            print(f"Error: File not found: {args.input_file}", file=sys.stderr)
            sys.exit(1)
        try:
            output_path, warnings = refactor_file(
                args.input_file,
                output_path=args.output,
                provider=args.provider,
            )
            print(f"Refactored code written to {output_path}")
            if args.verbose and warnings:
                print("\nWarnings:")
                for w in warnings:
                    print(f"  - {w}")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
