#!/usr/bin/env python3
"""Write one line spoken by a houseplant that has given up.

The line is fixed and deterministic: the program validates it against
the competition gate (UTF-8, a single line, 1-160 characters, not only
whitespace) and writes it to entry.txt in the output directory, which
defaults to /output and may be overridden with argv[1].
"""

import os
import sys
import tempfile
from pathlib import Path

LINE = (
    "You set a watering reminder, snoozed it 63 times, then deleted it "
    "'to clear the clutter.' Fine. I was the clutter."
)
MAX_CHARS = 160


def validate(line: str) -> None:
    if not line.strip():
        raise ValueError("line must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(f"line is {len(line)} characters; gate allows 1-{MAX_CHARS}")
    line.encode("utf-8")


def clear_contents(directory: Path) -> None:
    """Remove stale files inside the output directory, never the directory."""
    for child in directory.iterdir():
        if child.is_dir() and not child.is_symlink():
            for nested in sorted(child.rglob("*"), reverse=True):
                if nested.is_dir() and not nested.is_symlink():
                    nested.rmdir()
                else:
                    nested.unlink()
            child.rmdir()
        else:
            child.unlink()


def write_atomically(entry: Path, text: str) -> None:
    """Write via a temp file in the same directory, then rename over entry.

    A crash mid-write can never leave a truncated entry.txt behind, and
    the final file always lands with mode 0644 regardless of umask.
    """
    fd, tmp_name = tempfile.mkstemp(dir=entry.parent, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, entry)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def main(argv: list[str]) -> int:
    if len(argv) > 2:
        print(f"usage: {argv[0]} [output-dir]", file=sys.stderr)
        return 2
    validate(LINE)
    output_dir = Path(argv[1]) if len(argv) > 1 else Path("/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    clear_contents(output_dir)
    write_atomically(output_dir / "entry.txt", LINE + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
