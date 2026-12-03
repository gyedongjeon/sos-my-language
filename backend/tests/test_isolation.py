"""The tests empty the data folder before each test, so it must never be a real one."""

import os
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).parent.parent


def test_tests_refuse_to_run_on_a_data_folder_that_is_not_their_own(tmp_path):
    # A plugin that imports the app before conftest.py could point it to a folder of the tests.
    # The "real" folder is one made for this test, so nothing is lost should the check fail.
    (tmp_path / "early.py").write_text("import app.paths\n")
    data = tmp_path / "real"
    data.mkdir()
    (data / "app.db").write_text("kept")
    dist = tmp_path / "dist"
    dist.mkdir()
    env = {
        **os.environ,
        "SOS_MY_LANGUAGE_DATA_DIR": str(data),
        "SOS_MY_LANGUAGE_FRONTEND_DIST": str(dist),
        "PYTHONPATH": os.pathsep.join([str(tmp_path), str(BACKEND)]),
    }
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "early", "tests/test_db.py"],
        cwd=BACKEND, capture_output=True, text=True, env=env,
    )  # fmt: skip
    assert (data / "app.db").read_text() == "kept"
    assert dist.exists()
    assert done.returncode != 0
    assert "not a folder of the tests" in done.stdout + done.stderr
