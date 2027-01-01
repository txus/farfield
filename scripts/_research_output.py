"""Protect research inputs and publish complete JSON reports atomically."""

import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


def check_output(parser: argparse.ArgumentParser, output: Path, *inputs: Path) -> None:
    """Check all recording and reference paths before starting expensive analysis."""
    if output.exists():
        for source in inputs:
            if source.exists() and output.samefile(source):
                parser.error(f"output must differ from every input: {source}")


def write_report(output: Path, report: dict) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    # A sibling temporary file keeps replace() on the same filesystem.
    stream = NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=output.parent, delete=False
    )
    temporary = Path(stream.name)
    try:
        with stream:
            json.dump(report, stream, indent=2, allow_nan=False)
            stream.write("\n")
        temporary.replace(output)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
