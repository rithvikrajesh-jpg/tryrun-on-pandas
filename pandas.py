"""Tiny, minimal `pandas`-like stub for local testing.

This provides a very small subset of the real pandas API:
- DataFrame: constructed from dict-of-lists or list-of-records
- Series: light wrapper around a list
- read_csv, concat

Not a replacement for real pandas — intended for lightweight tests.
"""
import csv
from typing import Any, Dict, List


class Series:
    def __init__(self, data, name=None):
        self._data = list(data)
        self.name = name

    def to_list(self):
        return list(self._data)

    def __repr__(self):
        return f"Series(name={self.name!r}, length={len(self._data)})"

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

    def __getitem__(self, idx):
        return self._data[idx]


class DataFrame:
    def __init__(self, data=None, columns=None):
        # internal storage: dict[col] -> list(values)
        self._data: Dict[str, List[Any]] = {}
        if data is None:
            self._data = {}
        elif isinstance(data, dict):
            # dict of lists
            for k, v in data.items():
                if isinstance(v, (list, tuple)):
                    self._data[k] = list(v)
                else:
                    raise ValueError("Dict values must be lists")
            # ensure equal lengths
            lengths = {len(v) for v in self._data.values()}
            if len(lengths) > 1:
                raise ValueError("All columns must have the same length")
        elif isinstance(data, list):
            # list of records (dicts)
            cols: List[str] = []
            for row in data:
                for k in row.keys():
                    if k not in cols:
                        cols.append(k)
            for c in cols:
                self._data[c] = []
            for row in data:
                for c in cols:
                    self._data[c].append(row.get(c))
        else:
            raise TypeError("Unsupported data type for DataFrame")

        if columns is not None:
            new = {}
            for c in columns:
                new[c] = self._data.get(c, [None] * self.nrows)
            self._data = new

    @property
    def columns(self):
        return list(self._data.keys())

    @property
    def nrows(self):
        if not self._data:
            return 0
        return len(next(iter(self._data.values())))

    @property
    def shape(self):
        return (self.nrows, len(self.columns))

    def head(self, n=5):
        rows = []
        for i in range(min(n, self.nrows)):
            row = {col: self._data[col][i] for col in self.columns}
            rows.append(row)
        return DataFrame(rows)

    def to_csv(self, path, index=False):
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(self.columns)
            for i in range(self.nrows):
                row = [self._data[col][i] for col in self.columns]
                writer.writerow(row)

    def to_dict(self, orient="list"):
        if orient == "list":
            return {c: list(v) for c, v in self._data.items()}
        elif orient == "records":
            recs = []
            for i in range(self.nrows):
                rec = {c: self._data[c][i] for c in self.columns}
                recs.append(rec)
            return recs
        else:
            raise ValueError("orient must be 'list' or 'records'")

    def __getitem__(self, key):
        if isinstance(key, str):
            return Series(self._data[key], name=key)
        elif isinstance(key, list):
            new = {k: self._data[k] for k in key}
            return DataFrame(new)
        else:
            raise KeyError(key)

    def iterrows(self):
        for i in range(self.nrows):
            yield (i, {c: self._data[c][i] for c in self.columns})

    def __repr__(self):
        preview = self.head(5).to_dict(orient="records")
        return f"DataFrame({self.nrows} rows x {len(self.columns)} cols)\n{preview}"


def _try_cast(val: str):
    if val is None:
        return None
    s = val.strip()
    if s == "":
        return None
    try:
        if "." in s:
            return float(s)
        else:
            return int(s)
    except Exception:
        return val


def read_csv(path, **kwargs):
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for r in reader:
            casted = {k: _try_cast(v) for k, v in r.items()}
            rows.append(casted)
    return DataFrame(rows)


def concat(objs, axis=0):
    if axis != 0:
        raise NotImplementedError("Only axis=0 is supported")
    if not objs:
        return DataFrame()
    columns = []
    for o in objs:
        for c in o.columns:
            if c not in columns:
                columns.append(c)
    new = {c: [] for c in columns}
    for o in objs:
        for c in columns:
            if c in o._data:
                new[c].extend(o._data[c])
            else:
                new[c].extend([None] * o.nrows)
    return DataFrame(new)
