"""
Tests for ETL transformer utilities.
Run with: pytest tests/
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.utils.transformers import (
    add_column,
    change_dtype,
    deduplicate,
    drop_nulls,
    filter_rows,
    rename_columns,
)

SAMPLE = [
    {"id": "1", "name": "Alice", "age": "30", "city": "NYC"},
    {"id": "2", "name": "Bob",   "age": "",   "city": "LA"},
    {"id": "3", "name": "Alice", "age": "25", "city": "NYC"},
    {"id": "4", "name": "",      "age": "40", "city": ""},
]


class TestDropNulls:
    def test_drop_all_nulls(self):
        result = drop_nulls(SAMPLE, [])
        assert len(result) == 2  # Alice(30) and Alice(25)

    def test_drop_nulls_specific_column(self):
        result = drop_nulls(SAMPLE, ["age"])
        assert all(r["age"] not in (None, "", "NULL") for r in result)

    def test_no_nulls_unchanged(self):
        clean = [{"a": "1", "b": "2"}]
        assert drop_nulls(clean, []) == clean


class TestRenameColumns:
    def test_rename(self):
        result = rename_columns(SAMPLE, {"name": "full_name"})
        assert "full_name" in result[0]
        assert "name" not in result[0]

    def test_unmapped_columns_unchanged(self):
        result = rename_columns(SAMPLE, {"name": "full_name"})
        assert "id" in result[0]


class TestFilterRows:
    def test_equals(self):
        result = filter_rows(SAMPLE, "city", "==", "NYC")
        assert all(r["city"] == "NYC" for r in result)
        assert len(result) == 2

    def test_not_equals(self):
        result = filter_rows(SAMPLE, "city", "!=", "NYC")
        assert len(result) == 2

    def test_contains(self):
        result = filter_rows(SAMPLE, "name", "contains", "ali")
        assert len(result) == 2

    def test_greater_than(self):
        result = filter_rows([{"v": "5"}, {"v": "3"}, {"v": "8"}], "v", ">", "4")
        assert len(result) == 2

    def test_unknown_operator_raises(self):
        with pytest.raises(ValueError):
            filter_rows(SAMPLE, "city", "~=", "NYC")


class TestAddColumn:
    def test_literal(self):
        result = add_column(SAMPLE, "country", "USA")
        assert all(r["country"] == "USA" for r in result)

    def test_column_reference(self):
        result = add_column(SAMPLE, "label", "{name} ({city})")
        assert result[0]["label"] == "Alice (NYC)"


class TestChangeDtype:
    def test_to_int(self):
        data = [{"v": "3"}, {"v": "7"}]
        result = change_dtype(data, "v", "int")
        assert result[0]["v"] == 3

    def test_to_float(self):
        data = [{"v": "3.14"}]
        result = change_dtype(data, "v", "float")
        assert result[0]["v"] == pytest.approx(3.14)

    def test_to_bool(self):
        data = [{"v": "true"}, {"v": "false"}]
        result = change_dtype(data, "v", "bool")
        assert result[0]["v"] is True
        assert result[1]["v"] is False

    def test_bad_conversion_leaves_value(self):
        data = [{"v": "not_a_number"}]
        result = change_dtype(data, "v", "int")
        assert result[0]["v"] == "not_a_number"

    def test_unknown_dtype_raises(self):
        with pytest.raises(ValueError):
            change_dtype(SAMPLE, "id", "datetime")


class TestDeduplicate:
    def test_dedup_all(self):
        data = [{"a": "1"}, {"a": "1"}, {"a": "2"}]
        result = deduplicate(data, [])
        assert len(result) == 2

    def test_dedup_by_columns(self):
        result = deduplicate(SAMPLE, ["name"])
        names = [r["name"] for r in result]
        assert len(names) == len(set(names))
