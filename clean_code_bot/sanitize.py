"""Sanitization module for prompt injection defense."""

import ast
import re
from typing import Tuple, List

INJECTION_PATTERNS = [
    r"(?i)ignore\s+(previous|above|all)\s+(instructions|prompts?)",
    r"(?i)disregard\s+(your|all)\s+(instructions?|rules?)",
    r"(?i)new\s+instructions?",
    r"(?i)system\s*:\s*",
    r"(?i)you\s+are\s+a?\s*(different|new|other)",
    r"(?i)forget\s+(everything|all|your)",
    r"```\s*system",
    r"<\|.*?\|>",
    r"(?i)act\s+as\s+(a\s+)?",
    r"(?i)pretend\s+(you\s+are|to\s+be)",
    r"__import__\s*\(",
    r"eval\s*\(",
    r"exec\s*\(",
]

_CODE_FENCE = re.compile(r"```[\w]*", re.IGNORECASE)
_DANGEROUS_IMPORTS = re.compile(
    r"^\s*(import\s+os|import\s+sys|from\s+os|from\s+sys)", re.IGNORECASE
)


def validate_syntax(code: str) -> bool:
    """Validate that the input is valid Python syntax.

    Args:
        code: Source code to validate

    Returns:
        True if valid Python, False otherwise
    """
    try:
        ast.parse(code)
        return True
    except SyntaxError:
        return False


def scan_for_injections(code: str) -> List[str]:
    """Scan for potential prompt injection patterns.

    Args:
        code: Source code to scan

    Returns:
        List of detected injection pattern descriptions
    """
    warnings = []
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, code):
            warnings.append(f"Potential injection pattern detected: {pattern}")
    if _DANGEROUS_IMPORTS.search(code):
        warnings.append("Potentially dangerous import detected (os/sys)")
    return warnings


def strip_injection_content(code: str) -> Tuple[str, List[str]]:
    """Remove suspicious content from code.

    Args:
        code: Source code to sanitize

    Returns:
        Tuple of (sanitized_code, list_of_removed_items)
    """
    cleaned = code
    removed = []

    for pattern in INJECTION_PATTERNS:
        matches = re.findall(pattern, code, re.IGNORECASE)
        if matches:
            cleaned = re.sub(pattern, "[REDACTED]", cleaned, flags=re.IGNORECASE)
            removed.extend(matches)

    cleaned_lines = []
    for line in cleaned.split("\n"):
        if _DANGEROUS_IMPORTS.search(line):
            removed.append(line.strip())
            cleaned_lines.append(f"# [REDACTED] {line.strip()}")
        else:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines), [str(r) for r in removed]


def sanitize(code: str, max_chars: int = 50000) -> Tuple[str, List[str]]:
    """Main sanitization function.

    Args:
        code: Source code to sanitize
        max_chars: Maximum allowed characters

    Returns:
        Tuple of (sanitized_code, list_of_warnings)
    """
    warnings = []

    if len(code) > max_chars:
        warnings.append(
            f"File too large ({len(code)} chars), truncating to {max_chars}"
        )
        code = code[:max_chars]

    if not validate_syntax(code):
        warnings.append("Invalid Python syntax detected - proceeding anyway")

    injection_warnings = scan_for_injections(code)
    warnings.extend(injection_warnings)

    cleaned, removed = strip_injection_content(code)

    return cleaned, warnings
