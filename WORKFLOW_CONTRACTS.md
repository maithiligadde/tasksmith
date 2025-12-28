# TASKSMITH Internal Workflow Contracts

## Overview

Internal workflow contracts define the sequential execution patterns and data flows between TASKSMITH modules. Each workflow specifies input sources, processing steps, output destinations, and error handling paths without implementation details. Workflows ensure consistent module interactions while maintaining autonomy boundaries.

## Workflow Architecture

### Contract Structure
Each workflow contract includes:
- **Workflow Name**: Unique identifier
- **Trigger Conditions**: When the workflow initiates
- **Input Sources**: Data origins and schemas
- **Processing Sequence**: Step-by-step module interactions
- **Output Destinations**: Where results are stored/ communicated
- **Error Handling**: Failure recovery paths
- **Performance Metrics**: Success criteria and monitoring points

### Data Flow Principles
- Unidirectional data flow where possible
- Immutable logging of all state changes
- Confidence scores propagated through chains
- Operator feedback loops integrated
- Safety boundaries enforced at each step

## Core Workflow Contracts

### 1. Blueprint Processing Workflow
**Purpose**: Convert operator goals into executable workpieces and plans.

**Trigger Conditions**:
- New blueprint creation
- Blueprint modification
- Scheduled weekly/monthly planning cycle
- Capacity changes detected

**Input Sources**:
- Blueprint objects from operator input
- Historical performance data from gauge store
- Current capacity settings from operator preferences
- Active constraints from system configuration

**Processing Sequence**:

1. **Planning Module Input**:
   ```
   Input: {blueprints[], capacity, historical_metrics, constraints[]}
   Process: Validate blueprints, assess capacity fit
   Output: {validated_blueprints[], capacity_assessment, feasibility_score}
   ```

2. **Workpiece Generation**:
   ```
   Input: {validated_blueprints[], capacity_assessment}
   Process: Break down blueprints into time-bound workpieces
   Output: {workpieces[], dependency_graph, effort_estimates[]}
   ```

3. **Forge Plan Creation**:
   ```
   Input: {workpieces[], dependency_graph, capacity_limits}
   Process: Prioritize and schedule workpieces
   Output: {forge_plan, alternative_scenarios[], confidence_score}
   ```

4. **Gauge Integration**:
   ```
   Input: {forge_plan, historical_gauges}
   Process: Validate against performance baselines
   Output: {adjusted_plan, risk_assessment, confidence_updates}
   ```

**Output Destinations**:
- Workpiece store: New workpieces with status PLANNED
- Forge Plan store: Active execution plan
- Decision Log: Planning decisions with confidence scores
- Communication Module: Plan summary for operator review

**Error Handling**:
- Insufficient blueprint detail → Request clarification via Communication Module
- Capacity exceeded → Generate phased execution plan with REQUIRE_CONFIRMATION
- Conflicting dependencies → Present resolution options to operator

**Performance Metrics**:
- Planning completion time < 30 seconds
- Workpiece generation accuracy > 90%
- Operator acceptance rate > 70%

### 2. Execution Monitoring Workflow
**Purpose**: Track workpiece progress and maintain performance gauges.

**Trigger Conditions**:
- Workpiece status changes
- Scheduled hourly checks
- Operator activity signals
- Deadline approaching warnings

**Input Sources**:
- Active workpieces from workpiece store
- Execution timestamps from operator input
- Energy signals from operator context
- Baseline metrics from historical data

**Processing Sequence**:

1. **Status Assessment**:
   ```
   Input: {active_workpieces[], current_time, operator_signals}
   Process: Evaluate completion status and delays
   Output: {status_updates[], delay_alerts[], progress_metrics}
   ```

2. **Gauge Calculation**:
   ```
   Input: {status_updates[], progress_metrics, baseline_data}
   Process: Compute velocity, consistency, and pattern metrics
   Output: {gauges[], anomalies[], trend_analysis}
   ```

3. **Pattern Detection**:
   ```
   Input: {gauges[], historical_patterns, operator_history}
   Process: Identify procrastination, overload, or energy correlation patterns
   Output: {detected_patterns[], confidence_scores[], risk_indicators}
   ```

4. **Threshold Evaluation**:
   ```
   Input: {gauges[], active_thresholds, pattern_confidence}
   Process: Compare against warning/critical thresholds
   Output: {threshold_breaches[], escalation_candidates[], adjustment_recommendations}
   ```

**Output Destinations**:
- Gauge store: Updated performance metrics
- Decision Log: Monitoring observations
- Alert queue: Threshold breaches for escalation workflow
- Communication Module: Routine progress summaries

**Error Handling**:
- Missing execution data → Use baseline assumptions with reduced confidence
- Inconsistent timestamps → Flag for operator verification
- Gauge calculation failure → Fall back to manual thresholds

**Performance Metrics**:
- Monitoring latency < 5 seconds
- Gauge accuracy > 95%
- False positive rate < 5%

### 3. Reflection and Tempering Workflow
**Purpose**: Analyze performance patterns and generate improvement insights.

**Trigger Conditions**:
- End of daily period (6 PM local time)
- End of weekly period (Friday 6 PM)
- Operator manual request
- Significant performance changes detected

**Input Sources**:
- Completed workpieces from execution period
- Gauge history from monitoring workflow
- Decision log entries from all workflows
- Operator feedback from communication logs

**Processing Sequence**:

1. **Data Aggregation**:
   ```
   Input: {period_boundaries, execution_data[], gauge_history[], decision_log[]}
   Process: Collect and validate period data
   Output: {aggregated_metrics, data_completeness_score, gap_analysis}
   ```

2. **Discrepancy Analysis**:
   ```
   Input: {aggregated_metrics, planned_vs_actual_comparison}
   Process: Identify intent vs execution gaps
   Output: {discrepancies[], root_cause_analysis[], severity_ratings[]}
   ```

3. **Pattern Recognition**:
   ```
   Input: {discrepancies[], historical_patterns, blocker_history}
   Process: Detect recurring issues and success patterns
   Output: {identified_patterns[], blocker_analysis[], success_factors[]}
   ```

4. **Recommendation Generation**:
   ```
   Input: {patterns[], success_factors[], planning_parameters}
   Process: Generate specific improvement suggestions
   Output: {recommendations[], planning_adjustments[], confidence_assessments}
   ```

**Output Destinations**:
- Tempering Report store: Structured analysis report
- Planning Module: Updated parameters and thresholds
- Communication Module: Report summary for operator
- Decision Log: Reflection insights and adjustments

**Error Handling**:
- Insufficient period data → Generate partial report with caveats
- Conflicting evidence → Present balanced analysis with uncertainty flags
- Pattern detection failure → Fall back to basic metric comparisons

**Performance Metrics**:
- Report generation time < 60 seconds
- Insight accuracy > 85%
- Operator utilization rate > 75%

### 4. Escalation and Heat Check Workflow
**Purpose**: Manage critical attention requirements and intervention triggers.

**Trigger Conditions**:
- Monitoring workflow threshold breaches
- Decision module escalation recommendations
- Repeated autonomous action failures
- Critical deadline approaching with no progress

**Input Sources**:
- Threshold breach alerts from monitoring workflow
- Workpiece context from active execution
- Historical escalation attempts from decision log
- Operator response patterns from communication history

**Processing Sequence**:

1. **Escalation Assessment**:
   ```
   Input: {breach_details, workpiece_context, historical_attempts}
   Process: Evaluate severity and urgency requirements
   Output: {escalation_level, affected_workpieces[], priority_ranking}
   ```

2. **Heat Check Preparation**:
   ```
   Input: {escalation_level, affected_workpieces[], operator_patterns}
   Process: Generate targeted intervention message
   Output: {heat_check_message, follow_up_schedule, alternative_actions[]}
   ```

3. **Communication Execution**:
   ```
   Input: {heat_check_message, delivery_preferences, urgency_level}
   Process: Send escalation through appropriate channels
   Output: {communication_status, delivery_confirmation, response_deadline}
   ```

4. **Follow-up Management**:
   ```
   Input: {response_deadline, operator_response_status, escalation_outcome}
   Process: Track resolution or schedule follow-ups
   Output: {resolution_status, next_actions[], escalation_adjustments}
   ```

**Output Destinations**:
- Escalation Log: Heat check records and outcomes
- Communication Module: Escalation messages and follow-ups
- Decision Log: Escalation decisions and resolutions
- Workpiece store: Status updates for affected items

**Error Handling**:
- Communication failure → Queue for retry with increased urgency
- False escalation → Log and adjust monitoring thresholds
- Unresolved escalation → Escalate to REQUIRE_CONFIRMATION level

**Performance Metrics**:
- Escalation response time < 10 seconds
- Resolution rate > 80%
- False escalation rate < 10%

### 5. Decision and Autonomy Workflow
**Purpose**: Evaluate conditions and manage autonomy level transitions.

**Trigger Conditions**:
- State changes from any workflow
- Threshold evaluations from monitoring
- Time-based autonomy checks
- Operator feedback received

**Input Sources**:
- Current system state from all modules
- Active thresholds from configuration
- Historical decision outcomes from decision log
- Operator preferences and override history

**Processing Sequence**:

1. **State Evaluation**:
   ```
   Input: {current_state, active_thresholds, context_metrics}
   Process: Assess current conditions against autonomy rules
   Output: {state_assessment, threshold_comparisons[], autonomy_candidates}
   ```

2. **Confidence Assessment**:
   ```
   Input: {state_assessment, historical_performance, data_quality}
   Process: Calculate decision confidence using weighted formula
   Output: {confidence_score, confidence_factors[], uncertainty_analysis}
   ```

3. **Action Determination**:
   ```
   Input: {autonomy_candidates, confidence_score, safety_boundaries}
   Process: Select appropriate autonomy level and action
   Output: {recommended_action, autonomy_level, reasoning_chain[]}
   ```

4. **Transition Execution**:
   ```
   Input: {recommended_action, current_autonomy_level, reversibility_check}
   Process: Execute autonomy transition with logging
   Output: {transition_status, executed_actions[], rollback_options}
   ```

**Output Destinations**:
- Decision Log: All evaluation steps and decisions
- Autonomy State: Current level and transition history
- Alert System: High-confidence actions ready for execution
- Communication Module: Suggestions and confirmations

**Error Handling**:
- Conflicting evaluations → Escalate to REQUIRE_CONFIRMATION
- Boundary violation detected → Immediate return to OBSERVE
- Confidence calculation failure → Conservative default to SUGGEST

**Performance Metrics**:
- Decision time < 5 seconds
- Confidence accuracy > 90%
- Boundary compliance 100%

### 7. Quench Command Handling Workflow
**Purpose**: Process operator override commands and ensure immediate safety compliance.

**Trigger Conditions**:
- Explicit quench command received from operator
- Emergency stop request detected
- System safety violation detected

**Input Sources**:
- Operator quench command with scope specification
- Current system state across all modules
- Active autonomous actions in progress
- Pending decisions and confirmations

**Processing Sequence**:

1. **Command Validation**:
   ```
   Input: {quench_command, operator_identity, scope_specification}
   Process: Validate command authenticity and scope
   Output: {validated_command, affected_components, immediate_actions}
   ```

2. **State Preservation**:
   ```
   Input: {current_state, active_processes, pending_actions}
   Process: Capture current state before quench execution
   Output: {state_snapshot, reversible_actions, rollback_options}
   ```

3. **Immediate Quench Execution**:
   ```
   Input: {validated_command, affected_components, scope_specification}
   Process: Halt all specified autonomous activities
   Output: {quench_status, halted_actions, system_reset_level}
   ```

4. **State Reset and Logging**:
   ```
   Input: {system_reset_level, state_snapshot, quench_reasoning}
   Process: Reset autonomy to OBSERVE and log quench event
   Output: {reset_confirmation, decision_log_entry, recovery_guidance}
   ```

**Output Destinations**:
- All active workflows: Immediate halt signals
- Decision Log: Complete quench event record
- Autonomy State: Reset to OBSERVE level
- Communication Module: Quench confirmation and status

**Error Handling**:
- Invalid quench command: Request clarification while maintaining safety
- System halt failure: Force emergency reset to OBSERVE
- State preservation failure: Log error and proceed with quench

**Performance Metrics**:
- Quench execution time < 1 second
- 100% success rate for valid commands
- Complete state capture before reset

### 6. Communication and Feedback Workflow
**Purpose**: Manage all operator interactions and feedback loops.

**Trigger Conditions**:
- Operator messages received
- Scheduled summaries due
- Autonomous actions requiring confirmation
- Feedback requests from other workflows

**Input Sources**:
- Operator input from conversational interface
- Scheduled communication triggers
- Context data from relevant workflows
- Historical interaction patterns

**Processing Sequence**:

1. **Input Processing**:
   ```
   Input: {operator_message, context_data, interaction_history}
   Process: Parse intent and extract actionable content
   Output: {parsed_intent, extracted_data, confidence_score}
   ```

2. **Response Generation**:
   ```
   Input: {parsed_intent, relevant_context, communication_guidelines}
   Process: Generate appropriate response with confidence indicators
   Output: {response_message, suggested_actions[], follow_up_required}
   ```

3. **Feedback Integration**:
   ```
   Input: {operator_response, action_outcomes, satisfaction_indicators}
   Process: Update decision confidence and thresholds
   Output: {feedback_analysis, threshold_adjustments[], learning_updates}
   ```

4. **Follow-up Management**:
   ```
   Input: {follow_up_required, response_deadlines, escalation_criteria}
   Process: Schedule and track required follow-ups
   Output: {follow_up_schedule, status_tracking, completion_criteria}
   ```

**Output Destinations**:
- Communication Log: All interactions and responses
- Feedback Store: Processed operator feedback
- Decision Log: Confidence updates from feedback
- Other workflows: Processed operator inputs

**Error Handling**:
- Ambiguous input → Request clarification with specific questions
- Communication failure → Log and retry through alternative channels
- Feedback processing error → Flag for manual review

**Performance Metrics**:
- Response time < 3 seconds
- Understanding accuracy > 90%
- Feedback integration rate > 95%

## Cross-Workflow Coordination

### Synchronization Points
- Daily reflection workflow runs after execution monitoring completes
- Planning workflow waits for reflection insights before generation
- Escalation workflow can interrupt other workflows for critical alerts
- Communication workflow provides feedback to all other workflows

### Priority Hierarchy
1. Safety and override handling (highest priority)
2. Escalation and heat checks
3. Communication responses
4. Reflection and analysis
5. Planning and monitoring (lowest priority)

### Data Consistency
- All workflows use atomic transactions for state changes
- Decision log provides single source of truth for actions
- Confidence scores normalized across all workflows
- Timestamps synchronized to prevent race conditions

## Monitoring and Maintenance

### Workflow Health Metrics
- Execution success rate per workflow > 95%
- Average processing time within defined limits
- Error recovery rate > 99%
- Data consistency across workflow boundaries

### Failure Recovery
- Automatic restart on workflow failure
- State rollback for failed transactions
- Operator notification for critical workflow failures
- Manual intervention protocols for persistent issues

### Performance Optimization
- Caching strategies for frequently accessed data
- Parallel processing for independent workflow steps
- Load balancing for high-frequency workflows
- Resource allocation based on workflow priority
