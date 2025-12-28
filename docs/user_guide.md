# TASKSMITH User Guide

## Welcome to TASKSMITH

**"Quietly shaping your day, one honest metric at a time"**

TASKSMITH is an autonomous personal operations system that helps you plan, execute, and improve your daily work through intelligent automation and accountability.

---

## Quick Start

### Installation

```bash
# Install from PyPI
pip install tasksmith

# Or install from source
git clone https://github.com/tasksmith/tasksmith.git
cd tasksmith
pip install -e .
```

### First Launch

```bash
# Start the conversational interface
tasksmith

# Or launch the web interface
tasksmith --web

# Specify your operator ID
tasksmith --operator-id your_name
```

### Your First Blueprint

```
You: create blueprint for learning Python
TASKSMITH: Blueprint 'Learning Python' created successfully. Use it to generate executable workpieces.
```

---

## Core Concepts

### Blueprints
**Blueprints** are your high-level goals or projects. They represent what you want to achieve.

**Examples:**
- "Learn Python programming"
- "Launch mobile app"
- "Write novel"
- "Build home gym"

### Workpieces
**Workpieces** are concrete, time-bound tasks derived from blueprints. These are the actual work items you complete.

**Examples:**
- "Complete Python tutorial chapter 3" (2 hours, due tomorrow)
- "Design app wireframes" (4 hours, due Friday)
- "Write 1000 words" (3 hours, due today)

### Forge Plans
**Forge Plans** are weekly or daily execution plans that organize your workpieces by priority and capacity.

### Autonomy Levels
TASKSMITH operates through five autonomy levels:

1. **OBSERVE** - Monitors your work and collects data
2. **SUGGEST** - Provides recommendations and suggestions
3. **ACT** - Executes reversible actions automatically
4. **ESCALATE** - Triggers heat checks for urgent issues
5. **REQUIRE CONFIRMATION** - Requests approval for important decisions

### Gauges
**Gauges** are performance metrics that TASKSMITH tracks:

- **Velocity**: Workpieces completed per week
- **Consistency**: How steady your completion rate is
- **Procrastination**: Ratio of overdue work
- **Overload**: Capacity utilization indicator

---

## Using TASKSMITH

### Conversational Interface

TASKSMITH's primary interface is natural language conversation. Here are common commands:

#### Creating Goals
```
create blueprint for [goal]
create blueprint for learning data science
create blueprint for launching SaaS product
```

#### Checking Status
```
status
show me my progress
what's happening today?
how am I doing?
```

#### Managing Workpieces
```
complete workpiece [id]
mark task [id] as done
start working on [workpiece name]
```

#### Getting Help
```
help
what can you do?
show commands
```

#### Emergency Override
```
quench
override
stop all automation
cancel everything
```

### Web Interface

For a richer experience, use the web interface:

```bash
tasksmith --web
```

Then visit `http://localhost:5000` in your browser.

#### Dashboard Features
- **Real-time Metrics**: Current autonomy level and performance stats
- **Active Workpieces**: List of current tasks with deadlines
- **Recent Decisions**: Audit trail of autonomous actions
- **Chat Interface**: Direct conversation with TASKSMITH

#### Management Pages
- **Workpieces**: View, edit, and complete tasks
- **Blueprints**: Manage your high-level goals
- **Analytics**: Detailed performance metrics and trends
- **Settings**: Configure integrations and preferences

---

## Daily Workflow

### Morning Planning
1. **Check Status**: See what happened overnight
   ```
   You: status
   TASKSMITH: [Shows completed work, overdue items, current autonomy level]
   ```

2. **Review Suggestions**: TASKSMITH may have suggestions
   ```
   TASKSMITH: Based on your patterns, I suggest breaking large tasks into 2-hour chunks.
   You: yes
   ```

3. **Start Working**: Begin your highest priority workpiece
   ```
   You: start working on wireframes
   ```

### Throughout the Day
- **Complete Tasks**: Mark work as done
  ```
  You: complete workpiece wireframes
  ```

- **Check Progress**: Monitor your velocity
  ```
  You: how am I doing today?
  ```

- **Handle Escalations**: TASKSMITH may send heat checks for overdue work
  ```
  TASKSMITH: HEAT CHECK: Wireframes are 2 days overdue. Immediate attention required.
  ```

### Evening Reflection
- **Daily Summary**: TASKSMITH provides performance analysis
- **Weekly Planning**: On Fridays, new forge plans are generated
- **Improvement Insights**: Learn from your patterns

---

## Autonomy and Control

### Understanding Autonomy Levels

**OBSERVE Mode**
- TASKSMITH watches your work patterns
- Calculates performance metrics
- Learns your preferences
- No autonomous actions

**SUGGEST Mode**
- Provides recommendations
- Suggests improvements
- Waits for your approval
- Safe experimentation

**ACT Mode**
- Executes reversible actions
- Reprioritizes workpieces
- Adjusts deadlines slightly
- Can be quenched instantly

**ESCALATE Mode**
- Sends urgent notifications
- Re-surfaces ignored work
- Requires attention for blocked items

**REQUIRE CONFIRMATION Mode**
- Needs approval for important changes
- Prevents irreversible actions
- Maximum safety level

### Quench Command

The **quench** command immediately stops all autonomous actions:

```
quench
override
emergency stop
```

This instantly returns TASKSMITH to OBSERVE mode and cancels any pending actions.

### Safety Boundaries

TASKSMITH has strict safety rules:
- ✅ Never invents goals you didn't create
- ✅ Never removes goals without confirmation
- ✅ Never performs financial transactions
- ✅ Never modifies external systems without permission
- ✅ Always allows immediate override
- ✅ Uses metrics-based communication

---

## Performance Optimization

### Understanding Gauges

**Velocity Gauge**
- Measures workpieces completed per week
- Target: 3-5 workpieces/week for sustainable pace
- Too low: May indicate overload or procrastination
- Too high: May indicate work is too small

**Consistency Gauge**
- Measures how steady your completion rate is
- Target: 0.7-0.9 (70-90% consistency)
- Low consistency may indicate external disruptions

**Procrastination Gauge**
- Ratio of overdue workpieces
- Target: < 0.3 (less than 30% overdue)
- High values trigger escalation

**Overload Gauge**
- Capacity utilization
- Target: 0.8-1.1 (80-110% of capacity)
- Above 1.25 triggers automatic adjustments

### Improvement Strategies

**For High Procrastination:**
- Break workpieces into smaller chunks
- Set specific start times, not just deadlines
- Use timeboxing techniques

**For Inconsistency:**
- Establish regular work routines
- Minimize context switching
- Use the same work environment

**For Overload:**
- Reduce concurrent workpieces
- Extend deadlines where possible
- Focus on highest-impact work

**For Low Velocity:**
- Ensure workpieces are appropriately sized
- Remove blockers and dependencies
- Increase focus time

---

## Integrations

### Available Integrations

**Calendar Systems**
- Google Calendar: Schedule workpieces as events
- Outlook Calendar: Sync with Microsoft ecosystem

**Task Management**
- Todoist: Bidirectional sync with tasks
- Trello: Sync workpieces with boards/cards

**Email**
- Daily summaries sent to your inbox
- Escalation notifications

### Setup Instructions

#### Google Calendar
1. Go to Google Cloud Console
2. Create a project and enable Calendar API
3. Create OAuth2 credentials
4. Set environment variables:
   ```bash
   export TASKSMITH_GOOGLE_CLIENT_ID="your_client_id"
   export TASKSMITH_GOOGLE_CLIENT_SECRET="your_client_secret"
   ```

#### Email Integration
1. Configure SMTP settings:
   ```bash
   export TASKSMITH_EMAIL_SMTP="smtp.gmail.com"
   export TASKSMITH_EMAIL_USER="your_email@gmail.com"
   export TASKSMITH_EMAIL_PASSWORD="your_app_password"
   ```

### Configuration File

Create a `config/integrations.yaml`:

```yaml
google_calendar:
  enabled: true
  client_id: "your_client_id"
  client_secret: "your_client_secret"

email:
  enabled: true
  smtp_server: "smtp.gmail.com"
  smtp_port: 587
  username: "your_email@gmail.com"
  password: "your_app_password"

todoist:
  enabled: true
  api_token: "your_api_token"
```

---

## Troubleshooting

### Common Issues

**TASKSMITH won't start**
- Check Python version (3.8+ required)
- Ensure dependencies are installed: `pip install -e .`
- Check data directory permissions

**Web interface not loading**
- Ensure port 5000 is available
- Check Flask installation
- Try different port: `tasksmith --web --port 8000`

**High autonomy causing problems**
- Use `quench` to return to safe mode
- Check autonomy rules in settings
- Review decision log for unexpected actions

**Data corruption**
- TASKSMITH automatically creates backups
- Check `data/backups/` for recovery options
- Contact support if needed

### Getting Help

**Built-in Help**
```
You: help
TASKSMITH: [Shows available commands and features]
```

**Decision Log**
- Review autonomous actions in the web interface
- Check `data/decision_logs/` for detailed audit trail

**Logs**
- Application logs are in `tasksmith.log`
- Enable debug mode: `tasksmith --debug`

---

## Advanced Features

### Custom Autonomy Rules

Modify autonomy behavior by editing configuration files:

```yaml
autonomy:
  confidence_thresholds:
    suggest: 0.7
    act: 0.8
    escalate: 0.9

  time_limits:
    suggestion_timeout: 24  # hours
    escalation_window: 48   # hours

  capacity_limits:
    weekly_hours: 40
    daily_max: 8
```

### API Access

TASKSMITH provides a REST API for integrations:

```bash
# Get workpieces
curl http://localhost:5000/api/workpieces

# Send chat message
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "status"}'
```

### Data Export

Export your data for backup or migration:

```python
from src.storage import Storage
storage = Storage("data", "your_id")
storage.export_data("backup.json")
```

---

## Best Practices

### Getting Started
1. **Start Small**: Begin with 2-3 blueprints
2. **Use Realistic Deadlines**: Don't overcommit
3. **Review Daily**: Check in each morning and evening
4. **Allow Learning**: Let TASKSMITH adapt to your patterns

### Long-term Success
1. **Consistent Engagement**: Use TASKSMITH daily
2. **Honest Feedback**: Respond to suggestions thoughtfully
3. **Regular Calibration**: Review performance monthly
4. **Safety First**: Use quench when uncertain

### Performance Mindset
- **Focus on Patterns**: Look at trends, not individual days
- **Embrace Accountability**: Metrics help identify real issues
- **Iterate Gradually**: Small improvements compound over time
- **Stay Human**: TASKSMITH augments, doesn't replace, human judgment

---

## FAQ

**Q: Can TASKSMITH delete my data?**
A: No. TASKSMITH never deletes blueprints or workpieces without explicit confirmation.

**Q: What if TASKSMITH makes a bad suggestion?**
A: Simply ignore it or use the quench command. TASKSMITH learns from your responses.

**Q: Can I use TASKSMITH with my team?**
A: Currently TASKSMITH is single-user. Multi-user support is planned for future versions.

**Q: What happens if I lose internet connection?**
A: TASKSMITH works offline. Integrations sync when connection is restored.

**Q: Can TASKSMITH integrate with my existing tools?**
A: Yes, through APIs. Calendar, email, and task management integrations are supported.

**Q: Is my data secure?**
A: Data is stored locally in encrypted JSON format. No data is sent to external servers without your permission.

---

## Support and Community

- **Documentation**: https://tasksmith.readthedocs.io/
- **GitHub Issues**: https://github.com/tasksmith/tasksmith/issues
- **Discussions**: https://github.com/tasksmith/tasksmith/discussions

---

*Remember: TASKSMITH is your accountability partner, not your taskmaster. It provides honest metrics to help you achieve your goals through informed decisions and steady progress.*
