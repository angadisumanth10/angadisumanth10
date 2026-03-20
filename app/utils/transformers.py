"""
Pure transformation functions — stateless, no side effects.
"""


def drop_nulls(records: list[dict], columns: list[str]) -> list[dict]:
    """Remove rows where specified columns (or any column) are null/empty."""
    if not columns:
        return [r for r in records if all(v not in (None, "", "NULL") for v in r.values())]
    return [r for r in records if all(r.get(c) not in (None, "", "NULL") for c in columns)]


def rename_columns(records: list[dict], mapping: dict[str, str]) -> list[dict]:
    """Rename columns according to a mapping dict {old_name: new_name}."""
    return [{mapping.get(k, k): v for k, v in row.items()} for row in records]


def filter_rows(records: list[dict], column: str, operator: str, value: str) -> list[dict]:
    """Keep only rows matching the condition: column operator value."""
    ops = {
        "==":       lambda a, b: str(a) == str(b),
        "!=":       lambda a, b: str(a) != str(b),
        ">":        lambda a, b: float(a) > float(b),
        "<":        lambda a, b: float(a) < float(b),
        ">=":       lambda a, b: float(a) >= float(b),
        "<=":       lambda a, b: float(a) <= float(b),
        "contains": lambda a, b: str(b).lower() in str(a).lower(),
    }
    if operator not in ops:
        raise ValueError(f"Unknown operator: {operator}. Allowed: {list(ops)}")
    fn = ops[operator]
    return [r for r in records if fn(r.get(column, ""), value)]


def add_column(records: list[dict], name: str, expression: str) -> list[dict]:
    """
    Add a new column computed from an expression string.
    Column references use {column_name} syntax.
    Example expression: "{first_name} {last_name}"
    """
    result = []
    for row in records:
        value = expression
        for col in row:
            value = value.replace(f"{{{col}}}", str(row[col]))
        result.append({**row, name: value})
    return result


def change_dtype(records: list[dict], column: str, dtype: str) -> list[dict]:
    """Cast a column to int, float, str, or bool."""
    converters = {
        "int":   lambda v: int(float(v)),
        "float": lambda v: float(v),
        "str":   lambda v: str(v),
        "bool":  lambda v: v.lower() in ("true", "1", "yes"),
    }
    if dtype not in converters:
        raise ValueError(f"Unsupported dtype: {dtype}. Allowed: {list(converters)}")
    fn = converters[dtype]
    result = []
    for row in records:
        new_row = dict(row)
        try:
            new_row[column] = fn(row[column])
        except (ValueError, KeyError, AttributeError):
            pass  # leave value unchanged if conversion fails
        result.append(new_row)
    return result


def deduplicate(records: list[dict], columns: list[str]) -> list[dict]:
    """Remove duplicate rows, optionally scoped to specific columns."""
    seen: set = set()
    result = []
    for row in records:
        key = tuple(row.get(c) for c in columns) if columns else tuple(row.values())
        if key not in seen:
            seen.add(key)
            result.append(row)
    return result
