import json
from pathlib import Path
from typing import Any

def load_json_test_data(relative_path: str) -> dict[str, Any]:
    """
    Loads JSON test data from the project tests folder.
    Example: load_json_test_data("tests/test_data/user_test_data.json")
    """
    root = Path(__file__).resolve().parents[3]  #project hierarchy
    file_path = root / relative_path

    with file_path.open("r", encoding="utf-8") as f:
        return json.load(f)