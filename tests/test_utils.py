import json

from src.utils import get_transactions


def test_read_valid_file(tmp_path):
    file = tmp_path / "operations.json"
    file.write_text(json.dumps([{"id": 1, "amount": 100}]), encoding="utf-8")
    assert get_transactions(str(file)) == [{"id": 1, "amount": 100}]


def test_file_not_found():
    assert get_transactions("no_such_dir/no_file.json") == []


def test_empty_file(tmp_path):
    file = tmp_path / "empty.json"
    file.write_text("", encoding="utf-8")
    assert get_transactions(str(file)) == []


def test_not_a_list(tmp_path):
    file = tmp_path / "dict.json"
    file.write_text(json.dumps({"id": 1}), encoding="utf-8")
    assert get_transactions(str(file)) == []
