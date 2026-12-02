"""Keeps docs/PRIVACY.md honest: every test it names as proof of a privacy promise must really exist.
If someone renames or deletes one of those tests, this test fails and points at the broken promise."""

import importlib.util  # to load a test file by its path
import re  # to find "tests/file.py::test_name" in the document
from pathlib import Path  # file paths

BACKEND_FOLDER = Path(__file__).resolve().parent.parent  # backend/
PRIVACY_DOCUMENT = BACKEND_FOLDER.parent / "docs" / "PRIVACY.md"
TEST_REFERENCE = re.compile(r"`([\w/]+/tests/[\w/]+\.py|tests/[\w/]+\.py)::(test_\w+)`")  # `tests/test_chat.py::test_x` or a package's tests


def test_every_privacy_promise_points_to_a_real_test() -> None:
    references = TEST_REFERENCE.findall(PRIVACY_DOCUMENT.read_text())
    assert len(references) >= 20  # the document must keep backing its promises with tests
    missing = []
    for test_file, test_name in references:
        specification = importlib.util.spec_from_file_location(f"privacy_check_{Path(test_file).stem}", BACKEND_FOLDER / test_file)
        module = importlib.util.module_from_spec(specification)
        specification.loader.exec_module(module)  # loading the file is enough to see which tests it defines
        if not callable(getattr(module, test_name, None)):
            missing.append(f"{test_file}::{test_name}")
    assert missing == [], f"docs/PRIVACY.md promises tests that do not exist: {missing}"
