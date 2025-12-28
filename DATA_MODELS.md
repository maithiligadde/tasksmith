# TASKSMITH Data Models and State Transitions

## Data Model Overview

TASKSMITH uses structured data models to maintain state across all operations. All models include timestamps, versioning, and audit trails for transparency and reversibility.

## Core Data Models

### 1. Blueprint Model
Represents high-level operator goals that drive all planning activities.

**Schema:**
```json
{
  "id": "string (UUID)",
  "operator_id": "string",
  "title": "string (required)",
  "description": "string",
  "priority": "enum: LOW, MEDIUM, HIGH, CRITICAL",
  "deadline": "datetime (optional)",
  "created_at": "datetime",
  "updated_at": "datetime",
  "status": "enum: ACTIVE, COMPLETED, ARCHIVED",
  "tags": "array of strings",
  "metadata": "object (flexible key-value pairs)"
}
```

### 2. Workpiece Model
Concrete, time-bound executable units derived from blueprints.

**Schema:**
```json
{
  "id": "string (UUID)",
  "blueprint_id": "string (UUID)",
  "title": "string (required)",
  "description": "string",
  "estimated_effort": "number (hours)",
  "actual_effort": "number (hours, optional)",
  "priority": "number (1-10, calculated)",
  "deadline": "datetime",
  "dependencies": "array of workpiece_ids",
  "status": "enum: PLANNED, IN_PROGRESS, COMPLETED, ABANDONED, BLOCKED",
  "assigned_date": "datetime",
  "completed_at": "datetime (optional)",
  "created_at": "datetime",
  "updated_at": "datetime",
  "energy_requirement": "enum: LOW, MEDIUM, HIGH",
  "tags": "array of strings",
  "confidence_score": "number (0-1)",
  "replan_count": "number"
}
```

### 3. Forge Plan Model
Weekly and daily execution plans containing prioritized workpieces.

**Schema:**
```json
{
  "id": "string (UUID)",
  "operator_id": "string",
  "plan_type": "enum: WEEKLY, DAILY",
  "start_date": "datetime",
  "end_date": "datetime",
  "workpieces": "array of workpiece_ids with priority order",
  "total_estimated_effort": "number (hours)",
  "capacity_limit": "number (hours)",
  "status": "enum: DRAFT, ACTIVE, COMPLETED, ADJUSTED",
  "generated_at": "datetime",
  "adjusted_at": "datetime (optional)",
  "confidence_score": "number (0-1)",
  "adjustment_reason": "string"
}
```

### 4. Gauge Model
Metrics tracking execution velocity, consistency, and performance patterns.

**Schema:**
```json
{
  "id": "string (UUID)",
  "operator_id": "string",
  "metric_type": "enum: VELOCITY, CONSISTENCY, ENERGY_CORRELATION, PROCRASTINATION, OVERLOAD",
  "period": "enum: DAILY, WEEKLY, MONTHLY",
  "date": "datetime",
  "value": "number",
  "baseline": "number (historical average)",
  "threshold": "number (alert threshold)",
  "status": "enum: NORMAL, WARNING, CRITICAL",
  "context": "object (additional metric-specific data)",
  "calculated_at": "datetime"
}
```

### 5. Tempering Report Model
Daily and weekly reflection reports analyzing discrepancies and blockers.

**Schema:**
```json
{
  "id": "string (UUID)",
  "operator_id": "string",
  "report_type": "enum: DAILY, WEEKLY",
  "period_start": "datetime",
  "period_end": "datetime",
  "discrepancies": "array of discrepancy objects",
  "blockers": "array of blocker objects",
  "successes": "array of success objects",
  "recommendations": "array of recommendation objects",
  "overall_score": "number (0-1)",
  "generated_at": "datetime"
}
```

**Discrepancy Object:**
```json
{
  "workpiece_id": "string",
  "expected_completion": "datetime",
  "actual_status": "string",
  "gap_analysis": "string",
  "severity": "enum: LOW, MEDIUM, HIGH"
}
```

### 6. Decision Log Model
Audit trail for all autonomous decisions and actions.

**Schema:**
```json
{
  "id": "string (UUID)",
  "operator_id": "string",
  "decision_type": "enum: PLANNING, REPLANNING, ESCALATION, ADJUSTMENT, COMMUNICATION",
  "autonomy_level": "enum: OBSERVE, SUGGEST, ACT, ESCALATE, REQUIRE_CONFIRMATION",
  "context": "object (relevant data at decision time)",
  "reasoning": "string (plain language explanation)",
  "confidence_score": "number (0-1)",
  "actions_taken": "array of action objects",
  "reversible": "boolean",
  "quenched": "boolean (false by default)",
  "timestamp": "datetime"
}
```

**Action Object:**
```json
{
  "type": "string",
  "target_id": "string",
  "description": "string",
  "parameters": "object"
}
```

## State Transitions

### Workpiece State Machine

| Current State | Trigger | Next State | Conditions |
|---------------|---------|------------|------------|
| PLANNED | Operator starts work | IN_PROGRESS | Manual trigger |
| PLANNED | Deadline exceeded + no progress | ABANDONED | Autonomous after threshold |
| IN_PROGRESS | Completion confirmed | COMPLETED | Operator confirmation |
| IN_PROGRESS | Explicit abandonment | ABANDONED | Operator decision |
| IN_PROGRESS | Blocker identified + no resolution | BLOCKED | Autonomous detection |
| BLOCKED | Blocker resolved | IN_PROGRESS | Manual resolution |
| BLOCKED | Deadline exceeded + no resolution | ABANDONED | Autonomous after threshold |
| ABANDONED | Operator re-activates | PLANNED | Manual trigger |

**State Transition Rules:**
- All transitions logged in Decision Log
- ABANDONED state requires confirmation for permanent removal
- Transitions can be quenched (overridden) by operator
- Confidence scores updated on each transition

### Forge Plan State Machine

| Current State | Trigger | Next State | Conditions |
|---------------|---------|------------|------------|
| DRAFT | Operator approval | ACTIVE | Manual confirmation |
| ACTIVE | End of period | COMPLETED | Time-based |
| ACTIVE | Capacity exceeded | ADJUSTED | Autonomous detection |
| ACTIVE | New blueprint added | ADJUSTED | Autonomous replanning |
| ADJUSTED | Operator review | ACTIVE | Manual approval |
| COMPLETED | New period starts | DRAFT | Time-based generation |

### Autonomy Level Transitions

| Current Level | Trigger | Next Level | Conditions |
|---------------|---------|------------|------------|
| OBSERVE | Sufficient data + pattern detected | SUGGEST | Confidence > 0.7 |
| SUGGEST | No operator response + urgency | ACT | Time threshold exceeded |
| ACT | Action succeeds | OBSERVE | Normal operation |
| ACT | Action fails + impact low | ESCALATE | Failure threshold |
| ESCALATE | No resolution + critical impact | REQUIRE_CONFIRMATION | Escalation threshold |
| REQUIRE_CONFIRMATION | Operator approves | ACT | Explicit confirmation |
| REQUIRE_CONFIRMATION | Operator denies | OBSERVE | Explicit denial |
| Any | Operator quench | OBSERVE | Immediate override |

**Autonomy Rules:**
- Each transition requires decision logging
- Confidence scores determine escalation timing
- All levels can be quenched to OBSERVE
- REQUIRE_CONFIRMATION blocks until operator response

## Data Relationships

### Entity Relationships
```
Operator (1) ──── (N) Blueprint
    │
    ├─── (N) Workpiece (derived from Blueprint)
    │
    ├─── (N) Forge Plan
    │       └─── (N) Workpiece (assigned to plan)
    │
    ├─── (N) Gauge
    │
    ├─── (N) Tempering Report
    │       └─── (N) Discrepancy (references Workpiece)
    │
    └─── (N) Decision Log
            └─── (N) Action (references entities)
```

### Data Integrity Rules
- Blueprints cannot be deleted without operator confirmation
- Workpieces maintain referential integrity to blueprints
- Decision logs are immutable (append-only)
- State transitions must preserve data consistency
- All timestamps use UTC with timezone metadata

## Storage and Persistence

- **Primary Storage**: Encrypted JSON-based document store
- **Indexing**: Optimized for temporal queries and entity relationships
- **Backup**: Automatic versioning with point-in-time recovery
- **Caching**: In-memory state for active forge plans and gauges
- **Archival**: Automatic archival of completed periods after retention policy

## Data Validation Rules

- All required fields must be present
- Date ranges must be logical (end > start)
- Confidence scores must be 0-1
- Priority values within defined ranges
- State transitions must follow defined state machines
- External references must exist and be accessible
