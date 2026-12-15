"""Load client/hive (a script with no .py extension) for tests, with no network and a throwaway database."""
import importlib.util
import os
import tempfile
from importlib.machinery import SourceFileLoader
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HIVE_PATH = REPO / "client" / "hive"


def load_hive(name):
    os.environ["HIVE_DB"] = tempfile.NamedTemporaryFile(prefix="hive-test-", suffix=".db", delete=False).name
    os.environ["HIVE_URL"] = "http://127.0.0.1:9/intake"
    os.environ["HIVE_UPDATES_URL"] = "http://127.0.0.1:9/updates.json"
    loader = SourceFileLoader(name, str(HIVE_PATH))
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module
