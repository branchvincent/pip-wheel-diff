# SPDX-FileCopyrightText: 2023-present Stéphane Bidoul <stephane.bidoul@gmail.com>
#
# SPDX-License-Identifier: MIT

import shlex
import subprocess
from pathlib import Path


def diff_tool(tool: str, v1path: Path, v2path: Path):
    cmd = [*shlex.split(tool), v1path, v2path]
    subprocess.run(cmd, check=True)  # noqa: S603
