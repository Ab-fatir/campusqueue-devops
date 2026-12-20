import pytest
from pathlib import Path

Path("results").mkdir(exist_ok=True)

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    if outcome.get_result().failed and "browser" in item.funcargs:
        item.funcargs["browser"].save_screenshot("results/failed-" + item.name + ".png")
