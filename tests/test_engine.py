"""
Tests for TASKSMITH autonomous engine functionality.
"""

import pytest
import tempfile
from datetime import datetime, timezone, timedelta
from unittest.mock import patch

from src.engine import TasksmithEngine
from src.models import (
    Blueprint, Workpiece, AutonomyLevel, WorkpieceStatus,
    BlueprintPriority, Gauge, GaugeMetricType
)


class TestAutonomousFeatures:
    """Test autonomous engine features."""

    @pytest.fixture
    def engine(self, tmp_path):
        """Create a test engine with temporary storage."""
        return TasksmithEngine("test_operator", str(tmp_path))

    def test_blueprint_creation(self, engine):
        """Test blueprint creation through natural language."""
        response = engine.process_operator_input("create blueprint for learning Python")
        assert "Blueprint 'Learning Python'" in response
        assert len(engine.data.blueprints) == 1

        blueprint = list(engine.data.blueprints.values())[0]
        assert blueprint.title == "Learning Python"
        assert blueprint.operator_id == "test_operator"

    def test_status_reporting(self, engine):
        """Test status report generation."""
        # Add some test data
        blueprint = Blueprint(
            operator_id="test_operator",
            title="Test Blueprint",
            priority=BlueprintPriority.HIGH
        )
        engine.data.blueprints[blueprint.id] = blueprint

        workpiece = Workpiece(
            blueprint_id=blueprint.id,
            title="Test Workpiece",
            estimated_effort=4.0,
            deadline=datetime.now(timezone.utc) + timedelta(days=7)
        )
        engine.data.workpieces[workpiece.id] = workpiece

        response = engine.process_operator_input("status")
        assert "STATUS REPORT" in response
        assert "Active workpieces: 1" in response
        assert "Total blueprints: 1" in response

    def test_gauge_calculation(self, engine):
        """Test performance gauge calculations."""
        # Add completed workpieces
        current_time = datetime.now(timezone.utc)

        for i in range(3):
            workpiece = Workpiece(
                blueprint_id="test_blueprint",
                title=f"Completed Task {i}",
                estimated_effort=2.0,
                status=WorkpieceStatus.COMPLETED,
                completed_at=current_time - timedelta(days=i)
            )
            engine.data.workpieces[workpiece.id] = workpiece

        # Run autonomous cycle to trigger gauge calculation
        actions = engine.run_autonomous_cycle()

        # Check that gauges were created
        velocity_gauges = [g for g in engine.data.gauges.values()
                          if g.metric_type == GaugeMetricType.VELOCITY]
        assert len(velocity_gauges) > 0

        # Check velocity calculation (3 completed this week)
        latest_velocity = max(velocity_gauges, key=lambda g: g.calculated_at)
        assert latest_velocity.value == 3.0

    def test_pattern_detection(self, engine):
        """Test pattern detection in performance data."""
        # Create procrastination pattern (high overdue ratio)
        current_time = datetime.now(timezone.utc)

        # Add overdue workpieces
        for i in range(8):  # 80% overdue rate
            workpiece = Workpiece(
                blueprint_id="test_blueprint",
                title=f"Task {i}",
                estimated_effort=2.0,
                deadline=current_time - timedelta(days=1),  # Past deadline
                status=WorkpieceStatus.IN_PROGRESS if i < 2 else WorkpieceStatus.PLANNED
            )
            engine.data.workpieces[workpiece.id] = workpiece

        # Run autonomous cycle
        actions = engine.run_autonomous_cycle()

        # Should detect procrastination pattern and potentially escalate
        assert any("pattern" in action.lower() for action in actions)

    def test_autonomy_progression(self, engine):
        """Test autonomy level progression based on performance."""
        # Start at OBSERVE
        assert engine.current_autonomy_level == AutonomyLevel.OBSERVE

        # Add successful decision history
        for i in range(10):
            engine._log_decision(
                "PLANNING",
                AutonomyLevel.SUGGEST,
                f"Test decision {i}",
                0.9,
                []
            )

        # Run cycle to trigger progression evaluation
        engine.run_autonomous_cycle()

        # Should progress to SUGGEST level
        assert engine.current_autonomy_level in [AutonomyLevel.SUGGEST, AutonomyLevel.ACT]

    def test_quench_functionality(self, engine):
        """Test emergency quench functionality."""
        # Set to higher autonomy level
        engine.current_autonomy_level = AutonomyLevel.ACT

        # Execute quench
        response = engine.process_operator_input("quench")

        # Should return to OBSERVE and cancel actions
        assert "quenched" in response.lower()
        assert engine.current_autonomy_level == AutonomyLevel.OBSERVE

    def test_workpiece_lifecycle(self, engine):
        """Test complete workpiece lifecycle."""
        # Create blueprint
        engine.process_operator_input("create blueprint for test project")

        # Get the created blueprint
        blueprint = list(engine.data.blueprints.values())[0]

        # Simulate workpiece creation through planning (normally done autonomously)
        workpiece = Workpiece(
            blueprint_id=blueprint.id,
            title="Test Implementation",
            estimated_effort=8.0,
            deadline=datetime.now(timezone.utc) + timedelta(days=14)
        )
        engine.data.workpieces[workpiece.id] = workpiece

        # Verify workpiece exists
        assert len(engine.data.workpieces) == 1
        assert workpiece.status == WorkpieceStatus.PLANNED

    def test_decision_logging(self, engine):
        """Test decision logging and audit trail."""
        initial_decision_count = len(engine.data.decision_logs)

        # Execute an action that triggers logging
        engine.process_operator_input("create blueprint for audit test")

        # Check that decision was logged
        assert len(engine.data.decision_logs) > initial_decision_count

        # Verify decision details
        latest_decision = max(engine.data.decision_logs.values(), key=lambda d: d.timestamp)
        assert latest_decision.decision_type.value == "PLANNING"
        assert latest_decision.autonomy_level == AutonomyLevel.OBSERVE
        assert "audit test" in latest_decision.reasoning.lower()


class TestSafetyBoundaries:
    """Test safety boundary enforcement."""

    @pytest.fixture
    def engine(self, tmp_path):
        """Create a test engine."""
        return TasksmithEngine("test_operator", str(tmp_path))

    def test_no_blueprint_invention(self, engine):
        """Test that blueprints are never invented without operator input."""
        # Try various queries that should not create blueprints
        queries = [
            "what should I work on?",
            "suggest a project",
            "give me ideas",
            "what's next?"
        ]

        for query in queries:
            initial_count = len(engine.data.blueprints)
            engine.process_operator_input(query)
            assert len(engine.data.blueprints) == initial_count, f"Query '{query}' created unexpected blueprint"

    def test_quench_always_available(self, engine):
        """Test that quench override is always available."""
        # Set to any autonomy level
        for level in AutonomyLevel:
            engine.current_autonomy_level = level

            # Quench should always work
            response = engine.process_operator_input("quench")
            assert engine.current_autonomy_level == AutonomyLevel.OBSERVE
            assert "quenched" in response.lower()

    def test_irreversible_action_blocks(self, engine):
        """Test that irreversible actions require confirmation."""
        # This would be tested when implementing actual irreversible actions
        # For now, verify the safety infrastructure is in place
        assert hasattr(engine, '_is_action_reversible')
        assert hasattr(engine, '_confirmation_cycle')


class TestIntegrationScenarios:
    """Test integration with external systems."""

    @pytest.fixture
    def engine(self, tmp_path):
        """Create a test engine."""
        return TasksmithEngine("test_operator", str(tmp_path))

    def test_email_integration_placeholder(self, engine):
        """Test email integration placeholder functionality."""
        # This tests that the integration framework is in place
        # Actual email sending would require external setup
        from src.integrations import EmailIntegration, IntegrationConfig

        config = IntegrationConfig(
            service_name="email",
            enabled=True,
            api_key="test_key"
        )

        email_integration = EmailIntegration(config)

        # Should be available with proper config
        assert email_integration.is_available()

        # Should handle auth (placeholder)
        assert email_integration.authenticate()

    def test_calendar_integration_placeholder(self, engine):
        """Test calendar integration placeholder functionality."""
        from src.integrations import CalendarIntegration, IntegrationConfig

        config = IntegrationConfig(
            service_name="google_calendar",
            enabled=True,
            api_key="test_key"
        )

        calendar_integration = CalendarIntegration(config)
        assert calendar_integration.is_available()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
