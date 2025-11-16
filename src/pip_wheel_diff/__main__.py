# SPDX-FileCopyrightText: 2023-present Stéphane Bidoul <stephane.bidoul@gmail.com>
#
# SPDX-License-Identifier: MIT
"""
Download (or build) two wheels and launch a diff tool to compare them.

Accepts any pip installable requirement. Each spec will be downloaded/built,
unzipped, cleaned, and compared by running the specified diff tool.

Examples:
    pip-wheel-diff requests==2.32.5 git+https://github.com/psf/requests
    pip-wheel-diff click ./path/to/local/click
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .clean import clean_unpacked_wheel
from .diff_tool import diff_tool
from .pip import has_pip, obtain_with_pip
from .uv import has_uv, obtain_with_uv

if has_uv():
    obtain = obtain_with_uv
elif has_pip():
    obtain = obtain_with_pip
else:
    msg = "Nor uv, nor pip were found, please install one of them."
    raise SystemExit(msg)


class Formatter(argparse.ArgumentDefaultsHelpFormatter, argparse.RawTextHelpFormatter):
    pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=Formatter)
    parser.add_argument("spec1", help="The first wheel specification to compare. Passed to `pip install`.")
    parser.add_argument("spec2", help="The second wheel specification to compare. Passed to `pip install`.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--difftool",
        "-d",
        default=shutil.which("meld") or "diff -r",
        metavar="CMD",
        help="The command invoked to display the diff.",
    )
    group.add_argument(
        "-u",
        action="store_true",
        dest="unified",
        help="Produce a unified diff. Shorthand for --difftool='diff -ru'.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    difftool = "diff -ru" if args.unified else args.difftool
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)
            # build 1
            v1path = tmppath / "v1"
            v1path.mkdir()
            obtain(args.spec1, v1path)
            clean_unpacked_wheel(v1path)
            # build 2
            v2path = tmppath / "v2"
            v2path.mkdir()
            obtain(args.spec2, v2path)
            clean_unpacked_wheel(v2path)
            # diff
            diff_tool(difftool, v1path, v2path)
    except subprocess.CalledProcessError as e:
        return e.returncode
    return 0


sys.exit(main())
