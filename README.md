# TASKSMITH
**Quietly shaping your day, one honest metric at a time**

TASKSMITH is an autonomous personal operations system designed to help individuals plan, execute, reflect, and recalibrate their daily work with clarity and accountability.

## Overview

TASKSMITH operates as an AI-powered operations manager that:
- Translates high-level goals into executable workpieces
- Monitors execution and performance metrics
- Provides autonomous suggestions and interventions
- Maintains strict safety boundaries and operator control
- Prioritizes accountability over motivation

## Key Features

- **Autonomous Planning**: Creates weekly and daily execution plans
- **Performance Monitoring**: Tracks velocity, consistency, and energy correlation
- **Intelligent Escalation**: Triggers heat checks when progress stalls
- **Safety-First Design**: Never acts without permission for irreversible actions
- **Complete Transparency**: Logs all decisions and reasoning
- **Operator Override**: Immediate quench capability at all times

## Architecture

TASKSMITH follows a modular architecture with:
- **Data Models**: Structured storage for blueprints, workpieces, plans, and metrics
- **Storage Layer**: Encrypted JSON-based persistence with backup/recovery
- **Core Engine**: Autonomous decision-making with 5-level progression
- **Conversational Interface**: Natural language interaction
- **Safety Mechanisms**: Non-negotiable boundaries and override controls

## Installation

### Prerequisites
- Python 3.8+
- No external dependencies for core functionality

### Setup
```bash
# Clone the repository
git clone https://github.com/tasksmith/tasksmith.git
cd tasksmith

# Install the package
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

## Usage

### Basic Usage
```bash
# Start TASKSMITH interactive mode
tasksmith

# Or with custom operator ID and data directory
tasksmith --operator-id my_name --data-dir ./my_data
```

### Command Line Options
- `--operator-id`: Unique identifier for the operator (default: "default")
- `--data-dir`: Directory for data storage (default: "./data")
- `--auto-cycle`: Enable automatic autonomous cycles
- `--cycle-interval`: Interval between autonomous cycles in seconds (default: 60)

### Interactive Commands
- Type natural language messages to interact
- `quench` or `override` to stop all autonomous actions
- `status` to view current system state
- `exit` to quit

### Example Interaction
```
You: Create a blueprint for learning Python
TASKSMITH: Blueprint created: "Learn Python Fundamentals"
[Autonomy Level: OBSERVE]

You: Show me my current workpieces
TASKSMITH: You have 3 active workpieces...
[Autonomy Level: OBSERVE]
```

## Autonomy Levels

TASKSMITH operates through five autonomy levels:

1. **OBSERVE**: Passive monitoring and data collection
2. **SUGGEST**: Propose actions with confidence levels
3. **ACT**: Execute reversible autonomous actions
4. **ESCALATE**: Trigger heat checks for critical issues
5. **REQUIRE CONFIRMATION**: Request approval for irreversible actions

## Safety Boundaries

TASKSMITH enforces strict safety rules:
- ✅ Never invents goals without permission
- ✅ Never removes goals without confirmation
- ✅ Never performs financial transactions
- ✅ Never modifies external systems without permission
- ✅ Always allows immediate operator override
- ✅ Uses metrics-driven communication only

## Data Storage

- **Format**: Encrypted JSON with atomic updates
- **Backup**: Automatic timestamped backups (last 10 retained)
- **Recovery**: Automatic recovery from corruption
- **Location**: `./data/{operator_id}_tasksmith.json`

## Development

### Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html
```

### Code Quality
```bash
# Format code
black src/

# Lint code
flake8 src/

# Type checking
mypy src/
```

### Project Structure
```
tasksmith/
├── src/                    # Source code
│   ├── __init__.py        # Package initialization
│   ├── models.py          # Data models and schemas
│   ├── storage.py         # Data persistence layer
│   ├── engine.py          # Core autonomous engine
│   └── main.py            # CLI interface
├── tests/                 # Test suite
├── data/                  # Data storage (created at runtime)
├── config/                # Configuration files
├── ARCHITECTURE.md        # System architecture documentation
├── DATA_MODELS.md         # Data model specifications
├── AUTONOMY_RULES.md      # Autonomy rules and thresholds
├── PROMPT_MODULES.md      # Prompt module definitions
├── WORKFLOW_CONTRACTS.md  # Internal workflow contracts
├── SAFETY_VALIDATION.md   # Safety mechanism validation
├── pyproject.toml         # Project configuration
└── README.md             # This file
```

## Terminology

TASKSMITH uses consistent internal terminology:
- **Operator**: You (the user)
- **Blueprint**: High-level goal or objective
- **Workpiece**: Concrete, time-bound task
- **Forge Plan**: Weekly/daily execution plan
- **Tempering**: Reflection and performance analysis
- **Gauge**: Performance metric
- **Heat Check**: Escalation for stalled progress
- **Quench**: Operator override command

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

MIT License - see LICENSE file for details

## Acknowledgments

TASKSMITH is built with a focus on ethical AI, operator agency, and measurable accountability in personal productivity systems.
