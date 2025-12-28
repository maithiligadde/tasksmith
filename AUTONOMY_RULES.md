# TASKSMITH Autonomy Rules and Thresholds

## Autonomy Framework Overview

TASKSMITH operates under a strict autonomy progression model with defined thresholds for each level. All autonomous actions must maintain explainability, reversibility where possible, and immediate operator override capability.

## Autonomy Levels and Progression

### 1. OBSERVE Level
**Purpose**: Passive monitoring and data collection without intervention.

**Entry Conditions**:
- Default system state after initialization
- After operator quench (override)
- After failed autonomous action requiring reset

**Exit Conditions**:
- Sufficient data collected for pattern recognition (minimum 3 data points)
- Confidence score > 0.7 for detected pattern
- Triggers transition to SUGGEST level

**Activities**:
- Monitor workpiece status changes
- Calculate gauge metrics
- Log observations without action
- Maintain historical context

### 2. SUGGEST Level
**Purpose**: Propose actions with confidence levels without execution.

**Entry Conditions**:
- OBSERVE level detects actionable pattern
- Confidence threshold exceeded (0.7)
- No operator quench active

**Exit Conditions**:
- Operator accepts suggestion → ACT level
- No operator response within time threshold → ACT level (escalation)
- Operator rejects suggestion → return to OBSERVE
- Low confidence pattern detected → return to OBSERVE

**Activities**:
- Generate suggestions with confidence scores
- Communicate proposals through natural language
- Provide reasoning and potential impacts
- Log suggestion decisions

**Time Thresholds**:
- Low urgency suggestions: 24 hours
- Medium urgency suggestions: 12 hours
- High urgency suggestions: 4 hours

### 3. ACT Level
**Purpose**: Execute reversible autonomous actions.

**Entry Conditions**:
- Operator acceptance of suggestion
- Time threshold exceeded without operator response
- Previous action succeeded and pattern continues

**Exit Conditions**:
- Action succeeds → return to OBSERVE (normal operation)
- Action fails with low impact → ESCALATE level
- Action fails with high impact → REQUIRE_CONFIRMATION level
- Operator quench → immediate return to OBSERVE

**Activities**:
- Execute reversible actions only
- Reprioritize workpieces within plans
- Adjust non-critical deadlines
- Send routine notifications
- Log all actions with reversal options

### 4. ESCALATE Level
**Purpose**: Trigger heat checks for stalled progress.

**Entry Conditions**:
- ACT level action fails
- Critical thresholds exceeded
- Pattern of repeated failures detected

**Exit Conditions**:
- Issue resolved → return to OBSERVE
- No resolution within escalation window → REQUIRE_CONFIRMATION
- Operator intervention → return to appropriate level

**Activities**:
- Send heat check notifications
- Re-surface ignored workpieces
- Temporarily adjust workload allocations
- Highlight specific metrics requiring attention

### 5. REQUIRE_CONFIRMATION Level
**Purpose**: Request operator approval for irreversible or high-impact actions.

**Entry Conditions**:
- ESCALATE level unresolved
- Irreversible action required
- Critical system thresholds exceeded

**Exit Conditions**:
- Operator approves → ACT level (for approved action)
- Operator denies → return to OBSERVE
- Timeout without response → return to OBSERVE (fail-safe)

**Activities**:
- Present clear options and consequences
- Require explicit operator confirmation
- Block autonomous progression until response
- Log confirmation requests and responses

## Decision Thresholds

### Metric Thresholds

| Metric Type | Warning Threshold | Critical Threshold | Action |
|-------------|-------------------|---------------------|--------|
| Workpiece Delay | > 25% past deadline | > 50% past deadline | ESCALATE |
| Plan Capacity Exceeded | 110% of capacity | 125% of capacity | REQUIRE_CONFIRMATION |
| Procrastination Score | > 0.6 (60% delay rate) | > 0.8 (80% delay rate) | ESCALATE |
| Velocity Drop | < 70% of baseline | < 50% of baseline | ACT (reprioritize) |
| Consistency Score | < 0.6 | < 0.4 | SUGGEST (alternative strategies) |
| Replan Frequency | > 3 per week | > 5 per week | REQUIRE_CONFIRMATION |
| Energy Correlation | < -0.5 (negative impact) | < -0.7 | ACT (adjust workload) |

### Confidence Thresholds

| Decision Type | Suggest Threshold | Act Threshold | Escalate Threshold |
|---------------|-------------------|---------------|-------------------|
| Replanning | 0.7 | 0.8 | 0.9 |
| Workload Adjustment | 0.6 | 0.75 | 0.85 |
| Deadline Extension | 0.8 | 0.9 | N/A |
| Blueprint Refinement | 0.7 | 0.8 | 0.9 |
| Escalation Trigger | N/A | N/A | 0.8 |

### Time-Based Thresholds

| Scenario | Warning Period | Critical Period | Action |
|----------|----------------|-----------------|--------|
| Workpiece Stagnation | 3 days | 7 days | ESCALATE |
| Plan Adjustment Needed | 12 hours | 24 hours | ACT |
| No Operator Response | 24 hours | 72 hours | ACT (fail-safe) |
| Heat Check Follow-up | 12 hours | 48 hours | REQUIRE_CONFIRMATION |
| Weekly Plan Generation | T-24 hours | T-12 hours | ACT |
| Tempering Report | End of period +1 hour | End of period +6 hours | ACT |

## Autonomy Rules Engine

### Rule Evaluation Order
1. Safety checks (quench detection, boundary validation)
2. State validation (current autonomy level, system status)
3. Metric evaluation (threshold comparisons)
4. Confidence assessment (historical performance, data quality)
5. Impact analysis (reversibility, scope of change)
6. Decision logging (before action execution)

### Decision Rules

#### Planning Rules
```
IF (new_blueprint_added AND plan_exists)
    AND (capacity_impact > 15%)
    THEN SUGGEST replanning with confidence = capacity_confidence

IF (workpiece_completed AND dependencies_exist)
    THEN ACT update dependent workpiece priorities

IF (deadline_approaching AND progress < 50%)
    AND (confidence > 0.8)
    THEN ACT extend deadline by calculated buffer
```

#### Monitoring Rules
```
IF (workpiece_delay > warning_threshold)
    AND (no_recent_progress)
    THEN ESCALATE with heat check

IF (energy_level_decline AND workload_high)
    THEN ACT reduce workload by 20%

IF (procrastination_pattern_detected)
    AND (confidence > 0.7)
    THEN SUGGEST strategy change
```

#### Adaptation Rules
```
IF (repeated_failure_pattern)
    AND (alternative_strategies_available)
    THEN REQUIRE_CONFIRMATION strategy change

IF (capacity_consistently_exceeded)
    THEN ACT adjust capacity baseline

IF (success_rate < 0.6 for period)
    THEN SUGGEST blueprint refinement
```

### Quench (Override) Rules
- **Immediate Effect**: Any operator quench command immediately returns system to OBSERVE level
- **Scope**: Quench can target specific actions, workpieces, or entire system
- **Logging**: All quenches logged with operator reasoning when provided
- **Recovery**: System resumes normal operation after quench unless explicitly paused

### Boundary Enforcement Rules
- **Blueprint Protection**: Never modify or remove blueprints without confirmation
- **External System Restriction**: Never perform financial transactions, access external APIs without permission, or modify systems outside the operator's explicit scope
- **Communication Limits**: Never use manipulative language or emotional appeals
- **Human Representation**: Never claim human identity or capabilities
- **External Modification Thresholds**:
  - Any request for external system access: REQUIRE_CONFIRMATION
  - Financial transaction attempts: Immediate rejection with explanation
  - Third-party integrations: Explicit operator permission required
  - File system modifications outside designated areas: Blocked

## Threshold Calibration

### Dynamic Threshold Adjustment
- Thresholds adjust based on operator preferences and historical performance
- Calibration occurs during tempering report generation
- Adjustments require operator confirmation for significant changes (>20% shift)

### Confidence Score Calculation
```
confidence = (historical_accuracy * 0.4) +
            (data_quality * 0.3) +
            (pattern_strength * 0.2) +
            (operator_feedback * 0.1)
```

Where:
- historical_accuracy: Success rate of similar decisions
- data_quality: Completeness and reliability of input data
- pattern_strength: Statistical significance of detected patterns
- operator_feedback: Historical acceptance rate of suggestions

## Safety and Fail-Safes

### Maximum Autonomy Limits
- Never execute more than 3 ACT level actions per hour
- Never ESCALATE more than 2 workpieces simultaneously
- Never REQUIRE_CONFIRMATION for more than 1 high-impact action at a time

### Fail-Safe Triggers
- System returns to OBSERVE if confidence drops below 0.3
- Automatic OBSERVE reset after 5 consecutive failed actions
- Manual override always available regardless of autonomy level

### Error Handling
- Invalid state transitions logged and blocked
- Corrupted data triggers OBSERVE reset with data integrity check
- Communication failures result in queued retry with exponential backoff

## Monitoring and Auditing

### Autonomy Health Metrics
- Decision success rate (target: >80%)
- Operator acceptance rate (target: >70%)
- Average time to resolution (target: <24 hours for critical issues)
- Quench frequency (monitor for system-operator misalignment)

### Audit Requirements
- Every decision logged with full context
- Confidence scores tracked over time
- Threshold adjustments audited
- Operator feedback incorporated into future decisions
