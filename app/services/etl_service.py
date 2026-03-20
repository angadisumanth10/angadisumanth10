"""
ETL Service — orchestrates Extract → Transform → Load.
"""
import csv
import io
import json
from datetime import datetime

from ..utils.transformers import (
    add_column,
    change_dtype,
    deduplicate,
    drop_nulls,
    filter_rows,
    rename_columns,
)


class ETLService:

    # ── EXTRACT ────────────────────────────────────────────────────────────
    def extract(self, file) -> dict:
        filename = file.filename.lower()
        content = file.read().decode("utf-8-sig")

        if filename.endswith(".csv"):
            records = self._parse_csv(content)
        elif filename.endswith(".json"):
            records = json.loads(content)
            if isinstance(records, dict):
                records = [records]
        else:
            raise ValueError(f"Unsupported file type: {filename}")

        columns = list(records[0].keys()) if records else []
        return {
            "records": records,
            "columns": columns,
            "row_count": len(records),
            "source_file": file.filename,
            "extracted_at": datetime.utcnow().isoformat(),
        }

    def _parse_csv(self, content: str) -> list[dict]:
        reader = csv.DictReader(io.StringIO(content))
        return [row for row in reader]

    # ── TRANSFORM ──────────────────────────────────────────────────────────
    def transform(self, data: dict) -> dict:
        records = data.get("records", [])
        operations = data.get("operations", [])

        transform_log = []
        for op in operations:
            action = op.get("action")
            before = len(records)

            if action == "drop_nulls":
                records = drop_nulls(records, op.get("columns", []))
            elif action == "rename_columns":
                records = rename_columns(records, op.get("mapping", {}))
            elif action == "filter_rows":
                records = filter_rows(records, op["column"], op["operator"], op["value"])
            elif action == "add_column":
                records = add_column(records, op["name"], op["expression"])
            elif action == "change_dtype":
                records = change_dtype(records, op["column"], op["dtype"])
            elif action == "deduplicate":
                records = deduplicate(records, op.get("columns", []))
            else:
                raise ValueError(f"Unknown operation: {action}")

            transform_log.append(
                {"action": action, "rows_before": before, "rows_after": len(records)}
            )

        columns = list(records[0].keys()) if records else []
        return {
            "records": records,
            "columns": columns,
            "row_count": len(records),
            "transform_log": transform_log,
            "transformed_at": datetime.utcnow().isoformat(),
        }

    # ── LOAD ───────────────────────────────────────────────────────────────
    def load(self, data: dict) -> tuple[bytes, str]:
        records = data.get("records", [])
        if not records:
            raise ValueError("No records to load")

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

        filename = f"etl_output_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
        return output.getvalue().encode("utf-8"), filename
