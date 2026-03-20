"""
Integration-style tests for ETLService.
"""
import io
import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.etl_service import ETLService


class FakeFile:
    """Minimal file-like object mimicking Flask's FileStorage."""
    def __init__(self, content: str, filename: str):
        self.filename = filename
        self._data = content.encode("utf-8")

    def read(self):
        return self._data


CSV_CONTENT = "id,name,score\n1,Alice,90\n2,Bob,\n3,Charlie,75\n"
JSON_CONTENT = '[{"id":"1","name":"Alice"},{"id":"2","name":"Bob"}]'


@pytest.fixture
def svc():
    return ETLService()


class TestExtract:
    def test_csv(self, svc):
        f = FakeFile(CSV_CONTENT, "data.csv")
        result = svc.extract(f)
        assert result["row_count"] == 3
        assert "id" in result["columns"]

    def test_json(self, svc):
        f = FakeFile(JSON_CONTENT, "data.json")
        result = svc.extract(f)
        assert result["row_count"] == 2

    def test_unsupported_format(self, svc):
        f = FakeFile("data", "data.xlsx")
        with pytest.raises(ValueError):
            svc.extract(f)


class TestTransform:
    def test_drop_nulls(self, svc):
        f = FakeFile(CSV_CONTENT, "data.csv")
        extracted = svc.extract(f)
        result = svc.transform({
            "records": extracted["records"],
            "operations": [{"action": "drop_nulls", "columns": ["score"]}]
        })
        assert result["row_count"] == 2

    def test_filter_rows(self, svc):
        f = FakeFile(CSV_CONTENT, "data.csv")
        extracted = svc.extract(f)
        result = svc.transform({
            "records": extracted["records"],
            "operations": [{"action": "filter_rows", "column": "name", "operator": "==", "value": "Alice"}]
        })
        assert result["row_count"] == 1

    def test_transform_log(self, svc):
        f = FakeFile(CSV_CONTENT, "data.csv")
        extracted = svc.extract(f)
        result = svc.transform({
            "records": extracted["records"],
            "operations": [{"action": "deduplicate", "columns": []}]
        })
        assert len(result["transform_log"]) == 1


class TestLoad:
    def test_returns_csv_bytes(self, svc):
        records = [{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]
        output, filename = svc.load({"records": records})
        assert isinstance(output, bytes)
        assert filename.endswith(".csv")
        assert b"a,b" in output

    def test_empty_records_raises(self, svc):
        with pytest.raises(ValueError):
            svc.load({"records": []})
