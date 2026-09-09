"""Load only requested variables from a local .env, without shell evaluation."""

import os
from pathlib import Path
import re
import shlex


def load_env_file(path: Path, names: set[str]) -> set[str]:
    """Existing environment wins. Unrelated provider keys are never loaded.

    Single-line KEY=value and quoted values are supported; shell commands and
    variable interpolation are never evaluated. Errors mention only line numbers.
    """
    if not path.exists():
        return set()
    loaded = set()
    for number, line in enumerate(path.read_text().splitlines(), 1):
        match = re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$", line)
        if match is None or match[1] not in names or os.environ.get(match[1]):
            continue
        raw = match[2].strip()
        try:
            if raw.startswith(("'", '"')):
                parts = shlex.split(raw, comments=True, posix=True)
                if len(parts) != 1:
                    raise ValueError()
                value = parts[0]
            else:
                value = re.split(r"\s+#", raw, maxsplit=1)[0].strip()
        except ValueError:
            raise ValueError(f"Invalid quoted .env value at line {number}") from None
        os.environ[match[1]] = value
        loaded.add(match[1])
    return loaded
