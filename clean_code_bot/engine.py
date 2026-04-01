"""Main engine pipeline for Clean Code Bot."""

import re
from pathlib import Path
from typing import Tuple, List, Optional

from .sanitize import sanitize
from .prompts import build_messages
from .providers import call_llm
from .config import config

_CODE_FENCE_RE = re.compile(r"```python\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def _extract_code(response: str) -> str:
    """Extract Python code from markdown response.

    Args:
        response: LLM response text

    Returns:
        Extracted Python code or original response
    """
    matches = _CODE_FENCE_RE.findall(response)
    if matches:
        return matches[-1].strip()
    return response.strip()


def _default_output_path(input_path: Path) -> Path:
    """Generate default output path from input.

    Args:
        input_path: Input file path

    Returns:
        Output file path (clean_<original_name>.py)
    """
    return input_path.parent / f"clean_{input_path.name}"


def refactor_file(
    input_path: Path,
    output_path: Optional[Path] = None,
    provider: Optional[str] = None,
) -> Tuple[Path, List[str]]:
    """Refactor a Python file using LLM.

    Pipeline: read -> sanitize -> prompt -> LLM -> extract -> write

    Args:
        input_path: Path to input Python file
        output_path: Optional output path (default: clean_<input>.py)
        provider: LLM provider to use (openai/groq)

    Returns:
        Tuple of (output_path, list_of_warnings)

    Raises:
        FileNotFoundError: If input file doesn't exist
    """
    if not input_path.exists():
        raise FileNotFoundError(f"File not found: {input_path}")

    source = input_path.read_text(encoding="utf-8")
    return _refactor_internal(source, input_path, output_path, provider)


def refactor_from_string(
    source: str,
    provider: Optional[str] = None,
) -> Tuple[str, List[str]]:
    """Refactor Python code from a string.

    Args:
        source: Python source code string
        provider: LLM provider to use

    Returns:
        Tuple of (refactored_code, list_of_warnings)
    """
    refactored, warnings = _refactor_internal(source, None, None, provider)
    return str(refactored), warnings


def _refactor_internal(
    source: str,
    input_path: Optional[Path],
    output_path: Optional[Path],
    provider: Optional[str],
) -> Tuple[Path, List[str]]:
    """Internal refactoring implementation."""
    cleaned_source, warnings = sanitize(source, config.MAX_FILE_CHARS)

    messages = build_messages(cleaned_source)
    response = call_llm(messages, provider)
    refactored = _extract_code(response)

    dst: Path
    if output_path:
        dst = output_path
    elif input_path:
        dst = _default_output_path(input_path)
    else:
        raise ValueError("Either input_path or output_path must be provided")

    dst.write_text(refactored + "\n", encoding="utf-8")

    return dst, warnings
