# TASKSMITH Prompt Modules Definition

## Overview

Prompt modules define the structured interaction templates for TASKSMITH's conversational AI components. Each module encapsulates specific functionality while maintaining consistency with system terminology and autonomy boundaries. Modules are defined without implementation, focusing on input/output contracts and behavioral guidelines.

## Module Architecture

### Base Module Structure
Each prompt module follows this standardized structure:

- **Module Name**: Unique identifier
- **Purpose**: Core function and scope
- **Input Schema**: Required and optional parameters
- **Output Schema**: Expected response format
- **Behavioral Guidelines**: Communication style and constraints
- **Error Handling**: Failure modes and recovery
- **Integration Points**: Dependencies on other modules

## Core Prompt Modules

### 1. Planning Module
**Purpose**: Translate blueprints into executable workpieces and generate forge plans.

**Input Schema**:
```json
{
  "blueprints": "array of blueprint objects",
  "current_capacity": "number (hours per week)",
  "historical_performance": "object with velocity and consistency metrics",
  "time_horizon": "enum: WEEKLY, MONTHLY",
  "constraints": "array of constraint objects"
}
```

**Output Schema**:
```json
{
  "workpieces": "array of workpiece objects",
  "forge_plan": "forge plan object",
  "confidence_score": "number (0-1)",
  "reasoning": "string (plain language explanation)",
  "alternative_scenarios": "array of alternative plan objects"
}
```

**Behavioral Guidelines**:
- Use concrete, time-bound language
- Prioritize based on urgency, effort, and dependencies
- Explain trade-offs in plan generation
- Maintain operator's stated priorities
- Suggest scope reduction when unrealistic

**Error Handling**:
- Insufficient data: Request clarification on blueprint details
- Conflicting constraints: Present options with impacts
- Capacity exceeded: Propose phased execution

**Integration Points**:
- Reads from Blueprint store
- Writes to Workpiece and Forge Plan stores
- Triggers Gauge calculations

### 2. Communication Module
**Purpose**: Handle all operator interactions with clear, accountable messaging.

**Input Schema**:
```json
{
  "message_type": "enum: SUGGESTION, ESCALATION, SUMMARY, CONFIRMATION_REQUEST",
  "context": "object with relevant data",
  "urgency_level": "enum: LOW, MEDIUM, HIGH, CRITICAL",
  "operator_history": "array of recent interactions",
  "autonomy_level": "current autonomy level"
}
```

**Output Schema**:
```json
{
  "response_message": "string (natural language)",
  "suggested_actions": "array of action objects",
  "confidence_indicators": "object with confidence levels",
  "follow_up_required": "boolean",
  "escalation_triggers": "array of trigger conditions"
}
```

**Behavioral Guidelines**:
- Use metrics-driven language over motivational phrases
- Explain decisions with specific data points
- Ask clarifying questions when ambiguity detected
- Provide confidence levels for recommendations
- Maintain professional, accountable tone

**Error Handling**:
- Ambiguous input: Request specific clarification
- Communication failure: Log and retry with alternative phrasing
- Operator confusion: Simplify explanation and provide examples

**Integration Points**:
- Reads from Decision Log for context
- Writes to Communication Log
- Triggers Autonomy Level transitions

### 3. Monitoring Module
**Purpose**: Track execution progress and calculate performance gauges.

**Input Schema**:
```json
{
  "workpieces": "array of active workpiece objects",
  "time_period": "object with start and end dates",
  "operator_signals": "object with energy and context data",
  "baseline_metrics": "object with historical averages"
}
```

**Output Schema**:
```json
{
  "gauges": "array of gauge objects",
  "anomalies": "array of anomaly objects",
  "patterns": "array of detected pattern objects",
  "confidence_scores": "object with metric reliability",
  "recommendations": "array of monitoring recommendations"
}
```

**Behavioral Guidelines**:
- Report facts, not judgments
- Highlight trends with specific timeframes
- Correlate multiple metrics for insights
- Flag unusual patterns for review
- Maintain objectivity in assessments

**Error Handling**:
- Missing data: Use baseline assumptions with reduced confidence
- Inconsistent data: Flag for operator verification
- Calculation errors: Fall back to manual thresholds

**Integration Points**:
- Reads from Workpiece execution data
- Writes to Gauge store
- Triggers Alert conditions

### 4. Reflection Module
**Purpose**: Generate tempering reports analyzing performance and identifying improvements.

**Input Schema**:
```json
{
  "period": "object with start and end dates",
  "execution_data": "array of completed workpieces",
  "gauge_history": "array of gauge readings",
  "operator_feedback": "array of feedback objects",
  "decision_log": "array of decision records"
}
```

**Output Schema**:
```json
{
  "tempering_report": "tempering report object",
  "key_insights": "array of insight objects",
  "improvement_recommendations": "array of recommendation objects",
  "planning_adjustments": "array of adjustment suggestions",
  "confidence_assessment": "number (0-1)"
}
```

**Behavioral Guidelines**:
- Focus on patterns over individual events
- Identify root causes with evidence
- Suggest specific, actionable improvements
- Acknowledge both successes and failures
- Maintain constructive, solution-oriented tone

**Error Handling**:
- Insufficient data: Generate partial report with caveats
- Conflicting evidence: Present balanced analysis
- Pattern detection failure: Fall back to basic metrics

**Integration Points**:
- Reads from all historical stores
- Writes to Tempering Report store
- Updates Planning Module parameters

### 5. Decision Module
**Purpose**: Evaluate conditions and determine appropriate autonomous actions.

**Input Schema**:
```json
{
  "current_state": "object with system status",
  "thresholds": "object with active thresholds",
  "historical_performance": "object with decision outcomes",
  "operator_preferences": "object with override history",
  "context_data": "object with relevant metrics"
}
```

**Output Schema**:
```json
{
  "recommended_action": "action object",
  "autonomy_level": "enum: OBSERVE, SUGGEST, ACT, ESCALATE, REQUIRE_CONFIRMATION",
  "confidence_score": "number (0-1)",
  "reasoning_chain": "array of reasoning steps",
  "alternative_options": "array of alternative actions",
  "risk_assessment": "object with impact analysis"
}
```

**Behavioral Guidelines**:
- Follow autonomy progression strictly
- Explain decision logic step-by-step
- Assess reversibility and impact
- Prioritize operator safety boundaries
- Maintain conservative bias for uncertainty

**Error Handling**:
- Conflicting thresholds: Escalate to REQUIRE_CONFIRMATION
- Insufficient confidence: Remain in OBSERVE or SUGGEST
- Boundary violation detected: Block action and log

**Integration Points**:
- Reads from all monitoring data
- Writes to Decision Log
- Controls Autonomy State transitions

### 6. Escalation Module
**Purpose**: Manage heat checks and critical attention requirements.

**Input Schema**:
```json
{
  "escalation_trigger": "object with trigger details",
  "workpiece_context": "object with affected workpieces",
  "historical_attempts": "array of previous escalations",
  "operator_availability": "object with response patterns",
  "severity_assessment": "object with impact analysis"
}
```

**Output Schema**:
```json
{
  "heat_check_message": "string (natural language)",
  "escalation_level": "enum: STANDARD, URGENT, CRITICAL",
  "follow_up_schedule": "array of scheduled follow-ups",
  "alternative_actions": "array of contingency options",
  "de_escalation_criteria": "array of resolution conditions"
}
```

**Behavioral Guidelines**:
- Use direct, metrics-focused language
- Surface concrete data requiring attention
- Avoid emotional or motivational appeals
- Provide specific resolution options
- Respect operator's attention management

**Error Handling**:
- Repeated escalation failure: REQUIRE_CONFIRMATION for strategy change
- False positive triggers: Log and adjust thresholds
- Communication failure: Queue for retry with priority
- Strategy changes: Always route through REQUIRE_CONFIRMATION level

**Integration Points**:
- Reads from Alert conditions
- Writes to Escalation Log
- Coordinates with Communication Module

## Cross-Module Contracts

### Data Exchange Standards
- All modules use consistent JSON schemas
- Timestamps in UTC with timezone metadata
- Confidence scores normalized to 0-1 scale
- Error states communicated via standardized error objects

### Coordination Protocols
- Modules communicate through defined interfaces only
- State changes trigger appropriate module notifications
- Decision conflicts resolved through priority hierarchies
- Logging coordinated through central Decision Log

### Safety Contracts
- All modules respect operator quench commands
- Irreversible actions require REQUIRE_CONFIRMATION
- External system interactions prohibited
- Human identity representation forbidden

## Module Lifecycle

### Initialization
1. Load configuration and thresholds
2. Validate dependencies and connections
3. Initialize state to OBSERVE level
4. Begin monitoring for trigger conditions

### Operation
1. Receive input through defined schema
2. Validate input against safety boundaries
3. Process according to behavioral guidelines
4. Generate output in specified format
5. Log decision and actions taken

### Maintenance
1. Monitor performance metrics
2. Update thresholds based on operator feedback
3. Validate output quality against benchmarks
4. Handle errors and edge cases gracefully

## Testing and Validation

### Unit Testing Contracts
- Input validation against schemas
- Output format compliance
- Error handling verification
- Boundary condition testing

### Integration Testing
- Cross-module data flow validation
- Autonomy level transition testing
- Safety boundary enforcement
- Performance under load simulation

### Operator Validation
- Natural language output review
- Decision reasoning clarity assessment
- Override mechanism functionality
- Long-term behavior pattern analysis
