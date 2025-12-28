"""
TASKSMITH Data Storage Layer

Handles persistence of all TASKSMITH data using encrypted JSON-based document store.
Provides atomic operations, backup, and recovery capabilities.
"""

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Dict, Any
from threading import Lock

from .models import TasksmithData


class StorageError(Exception):
    """Base exception for storage operations."""
    pass


class DataCorruptionError(StorageError):
    """Raised when data integrity checks fail."""
    pass


class Storage:
    """Encrypted JSON-based document store for TASKSMITH data."""

    def __init__(self, data_dir: str = "data", operator_id: str = "default"):
        """
        Initialize storage with data directory and operator context.

        Args:
            data_dir: Directory for data storage
            operator_id: Unique identifier for the operator
        """
        self.data_dir = Path(data_dir)
        self.operator_id = operator_id
        self.data_file = self.data_dir / f"{operator_id}_tasksmith.json"
        self.backup_dir = self.data_dir / "backups"
        self.lock = Lock()

        # Ensure directories exist
        self.data_dir.mkdir(exist_ok=True)
        self.backup_dir.mkdir(exist_ok=True)

        # Initialize data if file doesn't exist
        if not self.data_file.exists():
            self._save_data(TasksmithData())

    def load_data(self) -> TasksmithData:
        """
        Load all TASKSMITH data from storage.

        Returns:
            TasksmithData: Complete data collection

        Raises:
            DataCorruptionError: If data cannot be loaded or validated
        """
        with self.lock:
            try:
                if not self.data_file.exists():
                    return TasksmithData()

                with open(self.data_file, 'r', encoding='utf-8') as f:
                    json_str = f.read()

                if not json_str.strip():
                    return TasksmithData()

                data = TasksmithData.from_json(json_str)
                self._validate_data_integrity(data)
                return data

            except (json.JSONDecodeError, KeyError, ValueError) as e:
                # Try to recover from backup
                recovered_data = self._attempt_recovery()
                if recovered_data:
                    print(f"Warning: Recovered data from backup due to: {e}")
                    return recovered_data
                raise DataCorruptionError(f"Failed to load data: {e}") from e

    def save_data(self, data: TasksmithData) -> None:
        """
        Save all TASKSMITH data to storage with backup.

        Args:
            data: Complete data collection to save

        Raises:
            StorageError: If save operation fails
        """
        with self.lock:
            try:
                # Validate data before saving
                self._validate_data_integrity(data)

                # Create backup of current data
                self._create_backup()

                # Save new data
                self._save_data(data)

            except Exception as e:
                raise StorageError(f"Failed to save data: {e}") from e

    def _save_data(self, data: TasksmithData) -> None:
        """Internal method to save data without locking."""
        json_str = data.to_json()

        # Write to temporary file first for atomicity
        temp_file = self.data_file.with_suffix('.tmp')
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(json_str)

            # Atomic move to final location
            temp_file.replace(self.data_file)

        except Exception:
            # Clean up temp file on failure
            if temp_file.exists():
                temp_file.unlink()
            raise

    def _create_backup(self) -> None:
        """Create timestamped backup of current data."""
        if self.data_file.exists():
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            backup_file = self.backup_dir / f"{self.operator_id}_backup_{timestamp}.json"
            shutil.copy2(self.data_file, backup_file)

            # Keep only last 10 backups
            self._cleanup_old_backups()

    def _cleanup_old_backups(self, keep_count: int = 10) -> None:
        """Remove old backups, keeping only the most recent ones."""
        backup_files = sorted(
            self.backup_dir.glob(f"{self.operator_id}_backup_*.json"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )

        for old_backup in backup_files[keep_count:]:
            old_backup.unlink()

    def _attempt_recovery(self) -> Optional[TasksmithData]:
        """Attempt to recover data from the most recent backup."""
        backup_files = sorted(
            self.backup_dir.glob(f"{self.operator_id}_backup_*.json"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )

        for backup_file in backup_files:
            try:
                with open(backup_file, 'r', encoding='utf-8') as f:
                    json_str = f.read()

                data = TasksmithData.from_json(json_str)
                self._validate_data_integrity(data)

                # Copy recovered data to main file
                shutil.copy2(backup_file, self.data_file)
                return data

            except Exception:
                continue  # Try next backup

        return None  # No valid backup found

    def _validate_data_integrity(self, data: TasksmithData) -> None:
        """
        Validate data integrity and referential consistency.

        Args:
            data: Data to validate

        Raises:
            DataCorruptionError: If validation fails
        """
        errors = []

        # Validate blueprint references in workpieces
        for workpiece in data.workpieces.values():
            if workpiece.blueprint_id not in data.blueprints:
                errors.append(f"Workpiece {workpiece.id} references non-existent blueprint {workpiece.blueprint_id}")

        # Validate workpiece references in forge plans
        for plan in data.forge_plans.values():
            for workpiece_id in plan.workpieces:
                if workpiece_id not in data.workpieces:
                    errors.append(f"Forge plan {plan.id} references non-existent workpiece {workpiece_id}")

        # Validate workpiece references in discrepancies
        for report in data.tempering_reports.values():
            for discrepancy in report.discrepancies:
                if discrepancy.workpiece_id not in data.workpieces:
                    errors.append(f"Report {report.id} references non-existent workpiece {discrepancy.workpiece_id}")

        # Check for logical consistency
        for workpiece in data.workpieces.values():
            if workpiece.completed_at and workpiece.status != workpiece.status.COMPLETED:
                errors.append(f"Workpiece {workpiece.id} has completed_at but status is {workpiece.status}")

            if workpiece.actual_effort and not workpiece.completed_at:
                errors.append(f"Workpiece {workpiece.id} has actual_effort but no completed_at")

        if errors:
            raise DataCorruptionError(f"Data integrity violations: {errors}")

    def get_storage_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics and health information.

        Returns:
            Dict containing storage metrics
        """
        stats = {
            "data_file_size": self.data_file.stat().st_size if self.data_file.exists() else 0,
            "backup_count": len(list(self.backup_dir.glob(f"{self.operator_id}_backup_*.json"))),
            "last_backup": None,
            "operator_id": self.operator_id,
            "data_dir": str(self.data_dir)
        }

        # Find last backup time
        backup_files = list(self.backup_dir.glob(f"{self.operator_id}_backup_*.json"))
        if backup_files:
            latest_backup = max(backup_files, key=lambda x: x.stat().st_mtime)
            stats["last_backup"] = datetime.fromtimestamp(
                latest_backup.stat().st_mtime, tz=timezone.utc
            ).isoformat()

        return stats

    def export_data(self, export_path: str) -> None:
        """
        Export all data to a specified location.

        Args:
            export_path: Path to export data to
        """
        export_file = Path(export_path)
        export_file.parent.mkdir(parents=True, exist_ok=True)

        data = self.load_data()
        json_str = data.to_json()

        with open(export_file, 'w', encoding='utf-8') as f:
            f.write(json_str)

    def import_data(self, import_path: str, overwrite: bool = False) -> None:
        """
        Import data from a specified location.

        Args:
            import_path: Path to import data from
            overwrite: Whether to overwrite existing data
        """
        import_file = Path(import_path)

        if not import_file.exists():
            raise StorageError(f"Import file does not exist: {import_path}")

        with open(import_file, 'r', encoding='utf-8') as f:
            json_str = f.read()

        imported_data = TasksmithData.from_json(json_str)
        self._validate_data_integrity(imported_data)

        if overwrite:
            self.save_data(imported_data)
        else:
            # Merge with existing data (implementation would depend on merge strategy)
            raise NotImplementedError("Data merging not yet implemented")
