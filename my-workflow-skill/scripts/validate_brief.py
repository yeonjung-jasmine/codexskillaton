#!/usr/bin/env python3
"""Validate a preview-based PM briefing JSON record."""

import json
import re
import sys
from pathlib import Path


def fail(message: str) -> None:
    print(f"Invalid briefing: {message}", file=sys.stderr)
    raise SystemExit(1)


SENSITIVE_PATTERNS = {
    "email address": re.compile(r"\b[^\s@]+@[^\s@]+\.[^\s@]+\b"),
    "API key or token": re.compile(r"\b(?:sk|pk|api)[_-][A-Za-z0-9_-]{12,}\b|\bBearer\s+\S+", re.I),
    "long payment-like number": re.compile(r"\b(?:\d[ -]?){13,19}\b"),
}


def validate_no_sensitive_strings(value: object) -> None:
    if isinstance(value, dict):
        for nested in value.values():
            validate_no_sensitive_strings(nested)
    elif isinstance(value, list):
        for nested in value:
            validate_no_sensitive_strings(nested)
    elif isinstance(value, str):
        for label, pattern in SENSITIVE_PATTERNS.items():
            if pattern.search(value):
                fail(f"contains possible {label}; remove or anonymize it")


def validate_item(item: dict, group: str) -> None:
    for field in ("title", "recommendationReason", "actionItem", "sourceUrl"):
        if not isinstance(item.get(field), str) or not item[field].strip():
            fail(f"{group} item requires {field}")
    if not item["sourceUrl"].startswith("https://"):
        fail(f"{group} item sourceUrl must use https")
    lines = item.get("summaryLines")
    if not isinstance(lines, list) or not 1 <= len(lines) <= 5:
        fail(f"{group} item summaryLines must contain 1 to 5 lines")
    if not all(isinstance(line, str) and line.strip() for line in lines):
        fail(f"{group} item summaryLines cannot be blank")


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: validate_brief.py <briefing.json>")
    record = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not isinstance(record, dict):
        fail("top-level JSON must be an object")
    validate_no_sensitive_strings(record)
    if record.get("schemaVersion") != 1:
        fail("schemaVersion must be 1")
    if record.get("sourceBasis") != "email_preview":
        fail("sourceBasis must be email_preview")
    for group in ("pmInsights", "trendTopics"):
        if not isinstance(record.get(group), list):
            fail(f"{group} must be a list")
        for item in record[group]:
            validate_item(item, group)
    print("Briefing is valid")


if __name__ == "__main__":
    main()
