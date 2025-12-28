"""
TASKSMITH Data Models

Core data structures for TASKSMITH autonomous operations system.
All models include audit trails, timestamps, and safety boundaries.
"""

import json
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict, field


class BlueprintStatus(Enum):
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    ARCHIVED = "ARCHIVED"


class BlueprintPriority(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class WorkpieceStatus(Enum):
    PLANNED = "PLANNED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    ABANDONED = "ABANDONED"
    BLOCKED = "BLOCKED"


class EnergyRequirement(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class ForgePlanStatus(Enum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    ADJUSTED = "ADJUSTED"


class PlanType(Enum):
    WEEKLY = "WEEKLY"
    DAILY = "DAILY"


class GaugeMetricType(Enum):
    VELOCITY = "VELOCITY"
    CONSISTENCY = "CONSISTENCY"
    ENERGY_CORRELATION = "ENERGY_CORRELATION"
    PROCRASTINATION = "PROCRASTINATION"
    OVERLOAD = "OVERLOAD"


class GaugeStatus(Enum):
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class ReportType(Enum):
    DAILY = "DAILY"
    WEEKLY = "WEEKLY"


class DecisionType(Enum):
    PLANNING = "PLANNING"
    MONITORING = "MONITORING"
    AUTONOMOUS_ACTION = "AUTONOMOUS_ACTION"
    ESCALATION = "ESCALATION"
    SAFETY_CHECK = "SAFETY_CHECK"
    REPLANNING = "REPLANNING"
    ADJUSTMENT = "ADJUSTMENT"
    COMMUNICATION = "COMMUNICATION"


class AutonomyLevel(Enum):
    OBSERVE = "OBSERVE"
    SUGGEST = "SUGGEST"
    ACT = "ACT"
    ESCALATE = "ESCALATE"
    REQUIRE_CONFIRMATION = "REQUIRE_CONFIRMATION"


# Common fields mixin (not a dataclass to avoid inheritance issues)
class ModelBase:
    """Common functionality for all models."""

    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary for serialization."""
        data = asdict(self)
        # Convert datetime objects to ISO format strings
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ModelBase':
        """Create model instance from dictionary."""
        # Convert ISO strings back to datetime objects
        for key, value in data.items():
            if isinstance(value, str) and 'T' in value and ('Z' in value or '+' in value or '-' in value[-6:]):
                try:
                    data[key] = datetime.fromisoformat(value.replace('Z', '+00:00'))
                except ValueError:
                    pass  # Keep as string if parsing fails
        return cls(**data)

    def update_timestamp(self) -> None:
        """Update the updated_at timestamp."""
        if hasattr(self, 'updated_at'):
            self.updated_at = datetime.now(timezone.utc)


@dataclass
class Blueprint(ModelBase):
    """Represents high-level operator goals."""
    operator_id: str
    title: str
    description: Optional[str] = None
    priority: BlueprintPriority = BlueprintPriority.MEDIUM
    deadline: Optional[datetime] = None
    status: BlueprintStatus = BlueprintStatus.ACTIVE
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Common fields
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Workpiece(ModelBase):
    """Concrete, time-bound executable units derived from blueprints."""
    blueprint_id: str
    title: str
    deadline: datetime
    description: Optional[str] = None
    estimated_effort: float = 0.0  # hours
    actual_effort: Optional[float] = None
    priority: int = 5  # 1-10, calculated
    dependencies: List[str] = field(default_factory=list)  # workpiece IDs
    status: WorkpieceStatus = WorkpieceStatus.PLANNED
    assigned_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    energy_requirement: EnergyRequirement = EnergyRequirement.MEDIUM
    tags: List[str] = field(default_factory=list)
    confidence_score: float = 0.5  # 0-1
    replan_count: int = 0

    # Common fields
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class ForgePlan(ModelBase):
    """Weekly and daily execution plans."""
    operator_id: str
    plan_type: PlanType
    start_date: datetime
    end_date: datetime
    workpieces: List[str] = field(default_factory=list)  # workpiece IDs with priority order
    total_estimated_effort: float = 0.0  # hours
    capacity_limit: float = 40.0  # hours
    status: ForgePlanStatus = ForgePlanStatus.DRAFT
    generated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    adjusted_at: Optional[datetime] = None
    confidence_score: float = 0.5  # 0-1
    adjustment_reason: Optional[str] = None

    # Common fields
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Gauge(ModelBase):
    """Performance metrics and monitoring data."""
    operator_id: str
    metric_type: GaugeMetricType
    period: str  # DAILY, WEEKLY, MONTHLY
    date: datetime
    value: float
    baseline: float = 0.0  # historical average
    threshold: float = 0.0  # alert threshold
    status: GaugeStatus = GaugeStatus.NORMAL
    context: Dict[str, Any] = field(default_factory=dict)  # metric-specific data
    calculated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # Common fields
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Discrepancy:
    """Analysis of gaps between intent and execution."""
    workpiece_id: str
    expected_completion: datetime
    actual_status: str
    gap_analysis: str
    severity: str  # LOW, MEDIUM, HIGH


@dataclass
class TemperingReport(ModelBase):
    """Daily and weekly reflection reports."""
    operator_id: str
    report_type: ReportType
    period_start: datetime
    period_end: datetime
    discrepancies: List[Discrepancy] = field(default_factory=list)
    blockers: List[Dict[str, Any]] = field(default_factory=list)
    successes: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[Dict[str, Any]] = field(default_factory=list)
    overall_score: float = 0.5  # 0-1
    generated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # Common fields
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Action:
    """Represents an autonomous action taken by the system."""
    type: str
    target_id: str
    description: str
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DecisionLog(ModelBase):
    """Audit trail for all autonomous decisions."""
    operator_id: str
    decision_type: DecisionType
    autonomy_level: AutonomyLevel
    context: Dict[str, Any] = field(default_factory=dict)
    reasoning: str = ""
    confidence_score: float = 0.5  # 0-1
    actions_taken: List[Action] = field(default_factory=list)
    reversible: bool = True
    quenched: bool = False  # False by default
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # Common fields
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


# Type aliases for collections
BlueprintCollection = Dict[str, Blueprint]
WorkpieceCollection = Dict[str, Workpiece]
ForgePlanCollection = Dict[str, ForgePlan]
GaugeCollection = Dict[str, Gauge]
TemperingReportCollection = Dict[str, TemperingReport]
DecisionLogCollection = Dict[str, DecisionLog]


@dataclass
class TasksmithData:
    """Container for all TASKSMITH data collections."""
    blueprints: BlueprintCollection = field(default_factory=dict)
    workpieces: WorkpieceCollection = field(default_factory=dict)
    forge_plans: ForgePlanCollection = field(default_factory=dict)
    gauges: GaugeCollection = field(default_factory=dict)
    tempering_reports: TemperingReportCollection = field(default_factory=dict)
    decision_logs: DecisionLogCollection = field(default_factory=dict)

    def to_json(self) -> str:
        """Serialize all data to JSON."""
        data = {
            'blueprints': {k: v.to_dict() for k, v in self.blueprints.items()},
            'workpieces': {k: v.to_dict() for k, v in self.workpieces.items()},
            'forge_plans': {k: v.to_dict() for k, v in self.forge_plans.items()},
            'gauges': {k: v.to_dict() for k, v in self.gauges.items()},
            'tempering_reports': {k: v.to_dict() for k, v in self.tempering_reports.items()},
            'decision_logs': {k: v.to_dict() for k, v in self.decision_logs.items()},
        }
        return json.dumps(data, indent=2, default=str)

    @classmethod
    def from_json(cls, json_str: str) -> 'TasksmithData':
        """Deserialize data from JSON."""
        data = json.loads(json_str)

        instance = cls()

        # Reconstruct blueprints
        for k, v in data.get('blueprints', {}).items():
            instance.blueprints[k] = Blueprint.from_dict(v)

        # Reconstruct workpieces
        for k, v in data.get('workpieces', {}).items():
            instance.workpieces[k] = Workpiece.from_dict(v)

        # Reconstruct forge plans
        for k, v in data.get('forge_plans', {}).items():
            instance.forge_plans[k] = ForgePlan.from_dict(v)

        # Reconstruct gauges
        for k, v in data.get('gauges', {}).items():
            instance.gauges[k] = Gauge.from_dict(v)

        # Reconstruct tempering reports
        for k, v in data.get('tempering_reports', {}).items():
            instance.tempering_reports[k] = TemperingReport.from_dict(v)

        # Reconstruct decision logs
        for k, v in data.get('decision_logs', {}).items():
            instance.decision_logs[k] = DecisionLog.from_dict(v)

        return instance
