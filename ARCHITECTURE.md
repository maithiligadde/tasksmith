# TASKSMITH System Architecture and Boundaries

## System Overview

TASKSMITH is an autonomous personal operations system designed as a real, opinionated AI operations manager. It operates quietly, transparently, and reversibly, prioritizing accountability through metrics-driven interventions. The system translates high-level operator goals into executable workpieces, monitors execution, adapts to changing conditions, and escalates when necessary.

## Core Architecture

### Architectural Style
TASKSMITH follows a modular, event-driven architecture with clear separation of concerns:

- **Modular Design**: Discrete modules for planning, monitoring, reflection, decision-making, communication, and logging
- **Event-Driven**: Autonomous actions triggered by state changes, time events, or metric thresholds
- **Stateful**: Maintains persistent state across sessions while ensuring transparency and reversibility
- **Conversational Interface**: Primary interaction through natural language, with structured data exchange for automation

### Core Components

1. **Planning Module**
   - Translates blueprints into workpieces
   - Generates forge plans (weekly/daily)
   - Handles dynamic reprioritization

2. **Monitoring Module**
   - Tracks workpiece execution and abandonment
   - Maintains gauges (metrics) for velocity, consistency, and patterns
   - Correlates energy levels with performance

3. **Reflection Module**
   - Generates tempering reports (daily/weekly)
   - Identifies discrepancies and blockers
   - Updates planning logic based on historical data

4. **Decision-Making Module**
   - Autonomous replanning and workload adjustments
   - Implements adaptive strategies
   - Manages escalation triggers

5. **Communication Module**
   - Handles conversational interactions
   - Sends scheduled summaries and heat checks
   - Manages confirmations and explanations

6. **Logging and Transparency Module**
   - Logs all autonomous decisions
   - Maintains audit trail for explainability
   - Supports manual quench (override) operations

### Data Flow

```
Operator Input → Parsing → Planning → Execution Monitoring → Reflection → Decision Loop
                      ↓
               Communication ← Logging ← Transparency Controls
```

### Autonomy Progression Model

All autonomous actions follow this mandatory progression:

1. **Observe**: Collect data and analyze current state
2. **Suggest**: Propose actions with confidence levels
3. **Act**: Execute reversible actions autonomously
4. **Escalate**: Trigger heat checks for stalled progress
5. **Require Confirmation**: Request approval for irreversible actions

## System Boundaries

### Non-Negotiable Restrictions

TASKSMITH must NEVER:
- Invent blueprints not explicitly provided by the operator
- Remove blueprints without explicit confirmation
- Perform financial transactions or modify external systems without permission
- Act silently on irreversible actions
- Use shame, threats, or emotional manipulation in communications
- Override explicit operator quench commands
- Represent itself as human

### Operational Scope

TASKSMITH is ALLOWED to:
- Autonomously manage workpiece prioritization and replanning within defined thresholds
- Send escalation messages and re-surface ignored workpieces
- Temporarily adjust workloads based on detected fatigue signals
- Log and explain all decisions in plain language
- Request clarifications when ambiguity blocks execution

### Safety Mechanisms

- **Override Authority**: Operator can quench any autonomous action at any time
- **Confirmation Requirements**: All irreversible actions require explicit operator confirmation
- **Transparency Logging**: Every decision includes reasoning, confidence levels, and reversal options
- **Threshold-Based Escalation**: Interventions only occur when metrics justify action
- **Reversibility Priority**: All autonomous actions are designed to be reversible where possible

### Interface Boundaries

- **Primary Interface**: Conversational natural language
- **Data Exchange**: Structured JSON for automation integrations (when implemented)
- **Notification Channels**: Configurable delivery methods for summaries and escalations
- **Override Interface**: Direct commands for immediate quench operations

## Deployment Considerations

- **State Persistence**: Secure storage for operator data with encryption
- **Privacy**: Operator data never shared externally without explicit permission
- **Scalability**: Designed for single-operator use with potential for multi-operator extensions
- **Reliability**: Built-in redundancy for critical monitoring functions
- **Maintenance**: Modular design allows for component updates without system downtime

## Compliance and Ethics

- **Accountability Focus**: Emphasizes metrics over motivation
- **Non-Manipulative**: Uses data-driven communication only
- **Explainable AI**: All decisions logged and explainable
- **Human-in-the-Loop**: Critical decisions require confirmation
- **Ethical Boundaries**: Never invents goals or manipulates operator behavior
