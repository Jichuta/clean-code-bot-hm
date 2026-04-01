"""Example output from Clean Code Bot - shows what the refactored code looks like.

Note: This is a demonstration of the expected output format.
Run: python main.py examples/dirty_data_processor.py
"""

"""Data processing module for analytics with filtering, transformation, and export capabilities."""

import csv
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional


@dataclass
class Record:
    """Represents a data record with analytics fields."""

    id: int
    name: str
    value: float
    timestamp: Optional[str] = None
    processed_value: Optional[float] = None


@dataclass
class Statistics:
    """Container for statistical metrics."""

    total: float
    average: float
    maximum: float
    minimum: float
    count: int


def filter_and_sort(data: list[dict], filter_value: float, sort_by: str) -> list[dict]:
    """Filter records by value threshold and sort results.

    Args:
        data: List of data records to process
        filter_value: Minimum value threshold for filtering
        sort_by: Field name to sort results by

    Returns:
        Filtered and sorted list of records
    """
    filtered = [item for item in data if item.get("value", 0) > filter_value]
    return sorted(filtered, key=lambda x: x.get(sort_by, ""))


def calculate_stats(numbers: list[float]) -> Statistics:
    """Calculate statistical metrics for a list of numbers.

    Args:
        numbers: List of numeric values

    Returns:
        Statistics object containing calculated metrics

    Raises:
        ValueError: If input list is empty
    """
    if not numbers:
        raise ValueError("Cannot calculate statistics for empty list")

    total = sum(numbers)
    count = len(numbers)

    return Statistics(
        total=total,
        average=total / count,
        maximum=max(numbers),
        minimum=min(numbers),
        count=count,
    )


def export_csv(data: list[dict], filepath: Path) -> None:
    """Export data records to CSV file.

    Args:
        data: List of data records to export
        filepath: Output file path
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "name", "value"])
        writer.writeheader()
        for row in data:
            writer.writerow({k: row.get(k) for k in ("id", "name", "value")})


def import_csv(filepath: Path) -> list[dict]:
    """Import data records from CSV file.

    Args:
        filepath: Input file path

    Returns:
        List of imported data records

    Raises:
        FileNotFoundError: If CSV file doesn't exist
    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"CSV file not found: {filepath}")

    with open(filepath, "r") as f:
        reader = csv.DictReader(f)
        return [
            {
                "id": int(row["id"]),
                "name": row["name"],
                "value": float(row["value"]),
            }
            for row in reader
        ]


def transform_data(raw_data: list[dict], multiplier: float) -> list[dict]:
    """Transform data by applying a multiplier to numeric values.

    Args:
        raw_data: List of data records to transform
        multiplier: Value to multiply each record's value by

    Returns:
        List of transformed records with processed_value field
    """
    return [
        {
            "id": item["id"],
            "processed_value": item["value"] * multiplier,
            "timestamp": item.get("timestamp", ""),
        }
        for item in raw_data
    ]


class DataHandler:
    """Handles data loading, filtering, and aggregation operations."""

    def __init__(self) -> None:
        self._data: list[dict] = []

    def load(self, raw_data: list[dict]) -> int:
        """Load raw data into the handler.

        Args:
            raw_data: List of data records

        Returns:
            Number of records loaded
        """
        self._data = list(raw_data)
        return len(self._data)

    def filter(self, field: str, threshold: float) -> int:
        """Filter data by field threshold.

        Args:
            field: Field name to filter on
            threshold: Minimum value threshold

        Returns:
            Number of records remaining after filtering
        """
        self._data = [
            record for record in self._data if record.get(field, 0) > threshold
        ]
        return len(self._data)

    def aggregate(self, field: str) -> float:
        """Calculate average of a numeric field.

        Args:
            field: Field name to aggregate

        Returns:
            Average value, or 0 if no data
        """
        if not self._data:
            return 0.0
        values = [record.get(field, 0) for record in self._data]
        return sum(values) / len(values)

    @property
    def records(self) -> list[dict]:
        """Get a copy of current data records."""
        return list(self._data)
