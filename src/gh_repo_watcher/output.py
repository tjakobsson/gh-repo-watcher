from __future__ import annotations

import json
from typing import Any

import yaml

OutputFormat = str


def format_output(records: list[dict[str, Any]], output_format: OutputFormat) -> str:
    if output_format == "json":
        return json.dumps(records, indent=2, sort_keys=True)
    if output_format == "yaml":
        return yaml.safe_dump(records, sort_keys=False).rstrip()
    if output_format == "table":
        return format_table(records)
    raise ValueError(f"Unsupported output format: {output_format}")


def format_table(records: list[dict[str, Any]]) -> str:
    if not records:
        return ""
    headers = list(records[0].keys())
    rows = [[_format_cell(record.get(header)) for header in headers] for record in records]
    widths = [
        max(len(header), *(len(row[index]) for row in rows)) for index, header in enumerate(headers)
    ]
    lines = ["  ".join(header.ljust(widths[index]) for index, header in enumerate(headers))]
    lines.append("  ".join("-" * width for width in widths))
    for row in rows:
        lines.append("  ".join(cell.ljust(widths[index]) for index, cell in enumerate(row)))
    return "\n".join(lines)


def _format_cell(value: Any) -> str:
    if value is None:
        return ""
    return str(value)
