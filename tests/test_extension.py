import shutil
import subprocess
from pathlib import Path

import pytest

from trujaman.paths import package_data

NODE = shutil.which("node")
SCRIPTS = sorted((package_data() / "extension").glob("*.js"))


@pytest.mark.skipif(NODE is None, reason="needs node")
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda script: script.name)
def test_extension_scripts_parse(script: Path, tmp_path: Path) -> None:
    module = tmp_path / f"{script.stem}.mjs"
    shutil.copy(script, module)
    result = subprocess.run(
        [str(NODE), "--check", str(module)], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
