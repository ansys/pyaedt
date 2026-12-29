"""Report new ty diagnostics in a fixed checkout of ansys/pyaedt-examples."""

from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import quote


def compare(base: Path, candidate: Path, downstream: Path, revision: str) -> None:
    """Check the same examples twice, changing only the PyAEDT source path."""
    scripts = sorted((downstream / "examples").rglob("*.py"))
    if not scripts:
        raise FileNotFoundError(f"No Python examples in {downstream}")
    for source in (base, candidate):
        if not (source / "ansys/aedt/core/__init__.py").is_file():
            raise FileNotFoundError(f"PyAEDT not found in {source}")

    with TemporaryDirectory() as temp:
        baseline = Path(temp) / "baseline.json"
        command = [
            "ty",
            "check",
            "examples",
            "--python",
            sys.prefix,
            "--python-platform",
            "win32",
            "--baseline",
            str(baseline),
            "--extra-search-path",
        ]
        subprocess.run(
            [*command, str(base.resolve()), "--update-baseline"], cwd=downstream, check=True, stdout=sys.stderr
        )
        existing = sum(map(len, json.loads(baseline.read_text(encoding="utf-8"))["files"].values()))
        # GitLab format provides structured locations. Only diagnostics are advisory, not tool failures.
        result = subprocess.run(
            [*command, str(candidate.resolve()), "--output-format", "gitlab", "--exit-zero"],
            cwd=downstream,
            check=True,
            stdout=subprocess.PIPE,
        )

    findings = set()
    for item in json.loads(result.stdout):
        location = item["location"]
        path = Path(location["path"]).as_posix()
        start = location["positions"]["begin"]
        findings.add((path, start["line"], start["column"], item["description"]))

    url = "https://github.com/ansys/pyaedt-examples"
    affected = len({path for path, *_ in findings})
    print("## PyAEDT examples compatibility\n")
    print(f"**{len(findings)} new findings in {affected} examples** (advisory)\n")
    print(
        f"Checked [{len(scripts)} scripts]({url}/tree/{revision}/examples) on both revisions without running AEDT. "
        f"Baseline: {existing} diagnostics.\n"
    )
    if findings:
        print("| Example | New diagnostic |")
        print("| --- | --- |")
        for path, line, column, description in sorted(findings):
            label = path.removeprefix("examples/")
            message = escape(description).replace("|", "&#124;").replace("\n", " ")
            print(f"| [{label}:{line}:{column}]({url}/blob/{revision}/{quote(path)}#L{line}) | {message} |")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("downstream", type=Path)
    parser.add_argument("revision", help="Examples commit SHA for source links")
    compare(**vars(parser.parse_args()))
