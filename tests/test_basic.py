"""
Comprehensive tests for TASKSMITH system.
"""

import pytest
import tempfile
from datetime import datetime, timezone, timedelta
from pathlib import Path
from unittest.mock import Mock, patch

from src.models import (
    Blueprint, Workpiece, TasksmithData, ForgePlan, Gauge,
    AutonomyLevel, WorkpieceStatus, BlueprintPriority, GaugeMetricType
)
from src.storage import Storage
from src.engine import TasksmithEngine
from src.integrations import IntegrationManager, IntegrationConfig


class TestDataModels:
    """Test data model functionality."""

    def test_blueprint_creation(self):
        """Test blueprint model creation and serialization."""
        from datetime import datetime, timezone

        blueprint = Blueprint(
            operator_id="test_operator",
            title="Test Blueprint",
            description="A test blueprint",
            priority=Blueprint.Priority.HIGH,
            deadline=datetime.now(timezone.utc)
        )

        assert blueprint.operator_id == "test_operator"
        assert blueprint.title == "Test Blueprint"
        assert blueprint.status == Blueprint.Status.ACTIVE

        # Test serialization
        data = blueprint.to_dict()
        assert "id" in data
        assert data["title"] == "Test Blueprint"

    def test_tasksmith_data_serialization(self):
        """Test TasksmithData serialization and deserialization."""
        data = TasksmithData()

        # Add a blueprint
        blueprint = Blueprint(
            operator_id="test",
            title="Test Blueprint",
            description="Test description"
        )
        data.blueprints[blueprint.id] = blueprint

        # Serialize and deserialize
        json_str = data.to_json()
        restored_data = TasksmithData.from_json(json_str)

        assert len(restored_data.blueprints) == 1
        restored_blueprint = list(restored_data.blueprints.values())[0]
        assert restored_blueprint.title == "Test Blueprint"


class TestStorage:
    """Test storage layer functionality."""

    def test_storage_initialization(self):
        """Test storage initialization and basic operations."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = Storage(temp_dir, "test_operator")

            # Test initial data load
            data = storage.load_data()
            assert isinstance(data, TasksmithData)

            # Test data save
            data.blueprints["test"] = Blueprint(
                operator_id="test",
                title="Test Blueprint"
            )
            storage.save_data(data)

            # Test data reload
            reloaded_data = storage.load_data()
            assert "test" in reloaded_data.blueprints

    def test_storage_stats(self):
        """Test storage statistics retrieval."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = Storage(temp_dir, "test_operator")

            stats = storage.get_storage_stats()
            assert "data_file_size" in stats
            assert "backup_count" in stats
            assert stats["operator_id"] == "test_operator"


class TestEngine:
    """Test engine functionality."""

    def test_engine_initialization(self):
        """Test engine initialization."""
        with tempfile.TemporaryDirectory() as temp_dir:
            engine = TasksmithEngine("test_operator", temp_dir)

            assert engine.operator_id == "test_operator"
            assert engine.current_autonomy_level.value == "OBSERVE"

    def test_quench_command(self):
        """Test quench command processing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            engine = TasksmithEngine("test_operator", temp_dir)

            response = engine.process_operator_input("quench all actions")
            assert "quenched" in response.lower()
            assert "OBSERVE" in response

    def test_basic_input_processing(self):
        """Test basic input processing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            engine = TasksmithEngine("test_operator", temp_dir)

            # Test general input (should not crash)
            response = engine.process_operator_input("hello tasksmith")
            assert isinstance(response, str)
            assert len(response) > 0


if __name__ == "__main__":
    pytest.main([__file__])
