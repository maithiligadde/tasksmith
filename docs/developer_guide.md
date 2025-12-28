# TASKSMITH Developer Guide

## Overview

This guide is for developers who want to contribute to TASKSMITH or understand its internal architecture. TASKSMITH is built as a production-grade autonomous personal operations system with strict safety boundaries and ethical AI principles.

---

## Architecture Deep Dive

### System Components

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   CLI/Web UI    │───▶│   Core Engine   │───▶│   Data Storage  │
│                 │    │                 │    │                 │
│ • Natural Lang  │    │ • Autonomy      │    │ • JSON Docs     │
│ • REST API      │    │ • Decision Log  │    │ • Atomic Ops    │
│ • Theme Support │    │ • Safety Bounds │    │ • Backup/Recov  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Integrations   │    │   Workflows     │    │   Analytics     │
│                 │    │                 │    │                 │
│ • Calendar      │    │ • Planning      │    │ • Gauges        │
│ • Email         │    │ • Execution     │    │ • Trends        │
│ • Task Mgmt     │    │ • Escalation    │    │ • Insights      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Autonomy Progression Model

TASKSMITH implements a five-level autonomy progression:

```mermaid
graph TD
    A[OBSERVE] --> B[SUGGEST]
    B --> C[ACT]
    C --> D[ESCALATE]
    D --> E[REQUIRE CONFIRMATION]
    E --> A
    C --> B
    D --> B
    E --> B

    A --> F[QUENCH]
    B --> F
    C --> F
    D --> F
    E --> F
    F --> A
```

**Level Characteristics:**

| Level | Actions | Reversibility | Trigger |
|-------|---------|---------------|---------|
| OBSERVE | Monitor, calculate gauges | N/A | Default state |
| SUGGEST | Provide recommendations | N/A | Pattern detected + confidence |
| ACT | Execute reversible actions | Fully reversible | User approval or timeout |
| ESCALATE | Send heat checks | N/A | Action failure or timeout |
| REQUIRE CONFIRMATION | Request approval | N/A | Irreversible action needed |

---

## Development Setup

### Prerequisites

- **Python 3.8+** - Core runtime
- **Git** - Version control
- **Docker** (optional) - Container development
- **Node.js** (optional) - Frontend development

### Local Development

1. **Clone Repository**
   ```bash
   git clone https://github.com/tasksmith/tasksmith.git
   cd tasksmith
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -e ".[dev]"
   ```

4. **Run Tests**
   ```bash
   pytest
   ```

5. **Start Development Server**
   ```bash
   python -m src.web  # Web interface
   # or
   python -m src.main  # CLI interface
   ```

### Docker Development

```bash
# Build and run with Docker Compose
docker-compose up --build

# Run tests in container
docker-compose exec tasksmith pytest

# Access web interface
open http://localhost:5000
```

### IDE Setup

**Recommended: VS Code**
- Install Python extension
- Install Pylance for type checking
- Configure workspace settings:

```json
{
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.linting.mypyEnabled": true,
    "python.formatting.provider": "black",
    "python.testing.pytestEnabled": true
}
```

---

## Code Organization

### Directory Structure

```
tasksmith/
├── src/                    # Source code
│   ├── __init__.py        # Package initialization
│   ├── models.py          # Data models and enums
│   ├── storage.py         # Persistence layer
│   ├── engine.py          # Core autonomous engine
│   ├── web.py             # Flask web application
│   ├── integrations.py    # External service integrations
│   ├── main.py            # CLI entry point
│   ├── templates/         # Jinja2 templates
│   │   └── *.html
│   └── static/            # CSS, JS assets
│       ├── css/
│       └── js/
├── tests/                 # Test suite
│   ├── test_*.py         # Unit and integration tests
├── docs/                  # Documentation
│   ├── user_guide.md     # User documentation
│   ├── api_reference.md  # API documentation
│   └── developer_guide.md # This file
├── config/                # Configuration files
├── data/                  # Runtime data storage
├── docker/                # Docker configurations
├── .github/               # GitHub Actions
└── *.yml, *.toml, etc.    # Project configuration
```

### Key Modules

#### `models.py` - Data Models
- **Purpose**: Define all data structures and state machines
- **Key Classes**: `Blueprint`, `Workpiece`, `ForgePlan`, `Gauge`, `DecisionLog`
- **Design**: Immutable dataclasses with JSON serialization
- **Testing**: Comprehensive model validation tests

#### `engine.py` - Core Engine
- **Purpose**: Implement autonomous decision-making and safety boundaries
- **Key Methods**: `process_operator_input()`, `run_autonomous_cycle()`
- **Design**: State machine with five autonomy levels
- **Safety**: All actions logged and reversible where possible

#### `storage.py` - Persistence Layer
- **Purpose**: Handle data persistence with backup and recovery
- **Features**: Atomic operations, automatic backups, integrity validation
- **Backend**: JSON files with optional future database support

#### `web.py` - Web Interface
- **Purpose**: Provide modern web UI with light/dark theme
- **Framework**: Flask with Jinja2 templates
- **Features**: REST API, real-time chat, responsive design

#### `integrations.py` - External Integrations
- **Purpose**: Connect with calendar, email, and task management systems
- **Design**: Abstract base classes with service-specific implementations
- **Safety**: All integrations require explicit permission

---

## Development Workflow

### 1. Choose an Issue
- Check [GitHub Issues](https://github.com/tasksmith/tasksmith/issues)
- Look for issues labeled `good first issue` or `help wanted`
- Comment on the issue to indicate you're working on it

### 2. Create a Branch
```bash
git checkout -b feature/your-feature-name
```

### 3. Write Code
- Follow existing code style (Black, Flake8, MyPy)
- Add comprehensive tests
- Update documentation
- Ensure safety boundaries are maintained

### 4. Test Your Changes
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Check code quality
flake8 src/
mypy src/
black --check src/
```

### 5. Update Documentation
- Update user guide if adding user-facing features
- Update API reference if adding/changing endpoints
- Update this developer guide if changing architecture

### 6. Submit Pull Request
- Ensure CI/CD passes
- Write clear PR description
- Reference related issues
- Request review from maintainers

---

## Testing Strategy

### Test Categories

#### Unit Tests (`tests/test_*.py`)
- Test individual functions and methods
- Mock external dependencies
- Fast execution, high coverage target

#### Integration Tests
- Test module interactions
- Test external integrations (with mocking)
- Test web API endpoints

#### End-to-End Tests (Future)
- Test complete user workflows
- Test autonomy progression
- Performance and load testing

### Testing Best Practices

1. **Test Safety Boundaries**
   ```python
   def test_quench_always_works(self, engine):
       # Ensure quench works from any autonomy level
       for level in AutonomyLevel:
           engine.current_autonomy_level = level
           engine.process_operator_input("quench")
           assert engine.current_autonomy_level == AutonomyLevel.OBSERVE
   ```

2. **Test Data Integrity**
   ```python
   def test_blueprint_references_valid(self, data):
       # Ensure all workpiece blueprint references exist
       for wp in data.workpieces.values():
           assert wp.blueprint_id in data.blueprints
   ```

3. **Test Autonomy Progression**
   ```python
   def test_autonomy_advances_correctly(self, engine):
       # Test OBSERVE → SUGGEST → ACT progression
       assert engine.current_autonomy_level == AutonomyLevel.OBSERVE
       # ... trigger conditions ...
       engine.run_autonomous_cycle()
       assert engine.current_autonomy_level == AutonomyLevel.SUGGEST
   ```

### Running Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_engine.py

# With coverage
pytest --cov=src --cov-report=html

# Verbose output
pytest -v

# Stop on first failure
pytest -x
```

---

## Safety and Ethics Guidelines

### Non-Negotiable Rules

TASKSMITH must **NEVER**:
- Invent goals without explicit operator input
- Delete blueprints without confirmation
- Perform financial transactions
- Modify external systems without permission
- Execute irreversible actions without approval
- Use manipulative or emotional language
- Override explicit operator commands

### Safety Implementation

1. **Input Validation**
   ```python
   def validate_input(self, input_text: str) -> bool:
       # Check for malicious patterns
       # Validate against safety boundaries
       # Log suspicious inputs
       pass
   ```

2. **Action Reversibility**
   ```python
   def is_action_reversible(self, action: Action) -> bool:
       reversible_types = {'REPRIORITIZE', 'EXTEND_DEADLINE', 'ADJUST_WORKLOAD'}
       return action.type in reversible_types
   ```

3. **Audit Trail**
   ```python
   def log_decision(self, decision_type, autonomy_level, reasoning, confidence, actions):
       # Create immutable decision log entry
       # Include full context and reasoning
       # Store with tamper-evident hashing
       pass
   ```

### Ethical AI Principles

1. **Transparency**: All decisions are explainable with specific reasoning
2. **User Control**: Immediate override capability at all times
3. **Conservative Defaults**: Start with minimal autonomy
4. **Learning from Feedback**: Adapt based on user responses
5. **Privacy Protection**: No data sent to external servers without permission

---

## Performance Optimization

### Profiling

```python
import cProfile
import pstats

def profile_function():
    profiler = cProfile.Profile()
    profiler.enable()

    # Code to profile
    engine = TasksmithEngine()
    engine.run_autonomous_cycle()

    profiler.disable()
    stats = pstats.Stats(profiler).sort_stats('cumulative')
    stats.print_stats(20)  # Top 20 functions
```

### Optimization Targets

- **Autonomous Cycle**: < 5 seconds
- **API Response**: < 500ms
- **Data Save**: < 1 second
- **Memory Usage**: < 100MB
- **Startup Time**: < 10 seconds

### Caching Strategy

```python
from functools import lru_cache
import time

@lru_cache(maxsize=100)
def calculate_gauge(operator_id: str, gauge_type: str) -> float:
    # Expensive calculation with caching
    pass

# Clear cache periodically
def clear_expired_cache():
    calculate_gauge.cache_clear()
```

---

## Debugging

### Logging Levels

```python
import logging

# Set logging level
logging.basicConfig(level=logging.DEBUG)

# Log autonomy transitions
logger.info(f"Autonomy: {old_level} -> {new_level}")

# Log decision reasoning
logger.debug(f"Decision confidence: {confidence}")
```

### Debug Mode

```bash
# Enable debug logging
export TASKSMITH_LOG_LEVEL=DEBUG

# Run with debug server
python -m src.web --debug
```

### Common Issues

1. **Import Errors**
   - Ensure virtual environment is activated
   - Check Python path: `python -c "import sys; print(sys.path)"`

2. **Data Corruption**
   - Check `data/backups/` for recovery
   - Validate JSON structure
   - Run integrity checks

3. **Performance Issues**
   - Profile with `cProfile`
   - Check memory usage with `memory_profiler`
   - Optimize database queries

---

## Deployment

### Docker Deployment

```bash
# Build image
docker build -t tasksmith .

# Run container
docker run -p 5000:5000 -v $(pwd)/data:/app/data tasksmith

# Use docker-compose for full stack
docker-compose up -d
```

### Cloud Deployment

#### AWS
```bash
# ECS Fargate
aws ecs create-service --cluster tasksmith --service-name web --task-definition tasksmith-web

# Lambda (serverless)
# Package with PyInstaller first
aws lambda create-function --function-name tasksmith --runtime python3.9 --handler lambda_function.lambda_handler --code fileb://tasksmith.zip
```

#### GCP
```bash
# Cloud Run
gcloud run deploy tasksmith --source . --platform managed

# App Engine
gcloud app deploy
```

#### Azure
```bash
# Container Instances
az container create --resource-group tasksmith --name web --image tasksmith --ports 5000

# Web Apps
az webapp up --name tasksmith --resource-group tasksmith
```

### Standalone Executable

```bash
# Build executable
python build_exe.py

# Run executable
./dist/TASKSMITH
```

---

## Contributing Guidelines

### Code Style

- **Black**: Automatic code formatting
- **Flake8**: Linting and style checking
- **MyPy**: Static type checking
- **Pre-commit hooks**: Automatic quality checks

### Commit Messages

```
type(scope): description

Types: feat, fix, docs, style, refactor, test, chore
Examples:
feat(engine): add pattern detection for procrastination
fix(web): resolve theme switching bug
docs(api): update endpoint documentation
```

### Pull Request Process

1. **Fork** the repository
2. **Create** a feature branch
3. **Commit** changes with clear messages
4. **Push** to your fork
5. **Create** pull request with:
   - Clear title and description
   - Reference to related issues
   - Screenshots for UI changes
   - Test coverage report

### Code Review Checklist

- [ ] Tests pass and coverage maintained
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] Safety boundaries preserved
- [ ] Performance impact assessed
- [ ] Breaking changes documented

---

## Future Development

### Planned Features

1. **Advanced NLP**: Better intent parsing and conversation flow
2. **Machine Learning**: Predictive analytics for optimal work patterns
3. **Team Support**: Multi-user collaboration features
4. **Mobile App**: React Native or Flutter implementation
5. **Voice Interface**: Integration with voice assistants

### Architectural Improvements

1. **Database Support**: PostgreSQL/MySQL for better performance
2. **Message Queue**: Redis/Celery for background processing
3. **WebSocket**: Real-time updates in web interface
4. **API Versioning**: Proper API versioning for external integrations
5. **Plugin System**: Extensible architecture for custom integrations

### Research Areas

1. **Autonomy Ethics**: Advanced safety mechanisms and value alignment
2. **Productivity Science**: Evidence-based productivity recommendations
3. **Human Factors**: Understanding human motivation and behavior patterns
4. **Privacy Preservation**: Advanced techniques for local AI processing

---

## Support

- **Issues**: [GitHub Issues](https://github.com/tasksmith/tasksmith/issues)
- **Discussions**: [GitHub Discussions](https://github.com/tasksmith/tasksmith/discussions)
- **Documentation**: [Read the Docs](https://tasksmith.readthedocs.io/)

---

*TASKSMITH represents a new paradigm in personal productivity tools - autonomous systems that augment human capability while maintaining strict ethical boundaries and user sovereignty.*
