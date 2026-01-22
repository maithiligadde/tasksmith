# TASKSMITH - Complete Testing Guide

## 📋 What is TASKSMITH?

**TASKSMITH** is an AI-powered autonomous personal operations system that helps you:
- Plan and organize tasks (called "workpieces")
- Track goals (called "blueprints")
- Monitor your productivity with metrics
- Get intelligent suggestions and interventions
- Maintain accountability through data-driven insights

## 🎯 Key Features

### 1. **Blueprint Management**
   - Create high-level goals
   - Track multiple objectives
   - Prioritize and organize

### 2. **Workpiece Management**
   - Break down goals into executable tasks
   - Set deadlines and effort estimates
   - Track status (Planned → In Progress → Completed)

### 3. **Autonomous Operations (5 Levels)**
   - **OBSERVE**: Passive monitoring and data collection
   - **SUGGEST**: Propose actions with confidence levels
   - **ACT**: Execute reversible autonomous actions
   - **ESCALATE**: Trigger alerts for critical issues
   - **REQUIRE CONFIRMATION**: Request approval for irreversible actions

### 4. **Performance Analytics**
   - Velocity tracking (workpieces completed per week)
   - Consistency metrics
   - Procrastination detection
   - Overload warnings

### 5. **Natural Language Interface**
   - Conversational interaction
   - Typo-tolerant NLP
   - Context-aware responses

### 6. **Safety Features**
   - Never invents goals without permission
   - Never removes goals without confirmation
   - Immediate override capability ("quench" command)
   - Complete transparency and logging

### 7. **Web Dashboard** (Optional)
   - Visual interface with light/dark mode
   - Real-time chat interface
   - Analytics and visualizations
   - System monitoring

## 📦 Installation & Setup

### Check Prerequisites
```bash
# Python 3.8+ (you have 3.10.6 ✓)
python3 --version

# Install Flask dependency
pip3 install flask
```

### Install TASKSMITH
```bash
# Option 1: Install in development mode
pip3 install -e .

# Option 2: Install dependencies manually
pip3 install flask
```

## 🚀 Running TASKSMITH

### Option 1: Run the Demo (Recommended First Step)
```bash
python3 TASKSMITH_DEMO.py
```
This shows a complete walkthrough of all features with examples.

### Option 2: Run CLI Interface
```bash
# Basic usage
python3 -m src.main

# With custom operator ID
python3 -m src.main --operator-id your_name

# With autonomous cycles enabled
python3 -m src.main --auto-cycle --cycle-interval 60
```

### Option 3: Run Web Interface
```bash
python3 -m src.web
```
Then open: http://127.0.0.1:5000

### Option 4: Run Complete Tests
```bash
python3 test_complete_workflow.py
```

## 🧪 Feature Testing Plan

### TEST 1: Basic Blueprint & Workpiece Creation
**Steps:**
1. Start CLI: `python3 -m src.main`
2. Create blueprint: `create blueprint for learning Python`
3. Create workpiece: `create workpiece for setting up Python environment`
4. Check status: `status`
5. Exit: `exit`

**Expected Result:**
- Blueprint created successfully
- Workpiece linked to blueprint
- Status shows 1 blueprint, 1 active workpiece

---

### TEST 2: Natural Language Understanding
**Steps:**
1. Try with typos: `crate blueprnt for lerning web dev`
2. Ask questions: `what should I work on next?`
3. Request help: `help me organize my tasks`

**Expected Result:**
- System understands despite typos
- Provides intelligent suggestions
- Contextual responses

---

### TEST 3: Workpiece Lifecycle
**Steps:**
1. Create blueprint: `create blueprint for fitness goals`
2. Create workpiece: `create workpiece for morning workout routine`
3. Complete workpiece: `complete morning workout`
4. Check status: `status`

**Expected Result:**
- Workpiece transitions from PLANNED → COMPLETED
- Analytics update with completion
- Velocity metrics calculated

---

### TEST 4: Autonomy Levels
**Steps:**
1. Start with OBSERVE level (default)
2. Create some workpieces (triggers progression to SUGGEST)
3. System makes suggestions automatically
4. Accept a suggestion (progresses to ACT)
5. Test override: `quench`

**Expected Result:**
- Autonomy level progresses based on interactions
- System suggests actions autonomously
- Override immediately returns to OBSERVE

---

### TEST 5: Safety & Override
**Steps:**
1. Create critical data
2. Use override: `quench`
3. Verify autonomy level drops
4. Try dangerous action (blueprint deletion)

**Expected Result:**
- Quench works immediately
- System requests confirmation for dangerous actions
- All actions are logged

---

### TEST 6: Performance Analytics
**Steps:**
1. Complete several workpieces
2. Request analytics: `show me my analytics`
3. Check gauges: `show gauges`

**Expected Result:**
- Velocity calculated
- Consistency metrics shown
- Performance trends displayed

---

### TEST 7: Web Interface
**Steps:**
1. Start web: `python3 -m src.web`
2. Open browser: http://127.0.0.1:5000
3. Test chat interface
4. Toggle dark mode
5. View analytics page

**Expected Result:**
- Dashboard loads with statistics
- Chat works like CLI
- Theme toggle functional
- Analytics visualized

---

### TEST 8: Error Handling
**Steps:**
1. Try empty input: (just press Enter)
2. Try gibberish: `asdfghjkl`
3. Try invalid command: `delete everything`
4. Try completing non-existent workpiece

**Expected Result:**
- Graceful error messages
- No crashes
- Helpful suggestions

---

## 📊 Testing Checklist

- [ ] **Installation**: Dependencies installed
- [ ] **Demo Script**: TASKSMITH_DEMO.py runs successfully
- [ ] **CLI Interface**: Can start and interact
- [ ] **Blueprint Creation**: Can create goals
- [ ] **Workpiece Creation**: Can create tasks
- [ ] **Status Check**: Status command works
- [ ] **Completion**: Can mark workpieces complete
- [ ] **NLP Understanding**: Handles typos and variations
- [ ] **Autonomy Progression**: Levels change appropriately
- [ ] **Safety Override**: Quench command works
- [ ] **Analytics**: Performance metrics calculated
- [ ] **Web Interface**: Dashboard loads and works
- [ ] **Chat Interface**: Web chat functional
- [ ] **Theme Toggle**: Light/dark mode works
- [ ] **Error Handling**: Graceful error messages
- [ ] **Data Persistence**: Data saves between sessions

---

## 🎮 Interactive Commands Reference

### Core Commands
- `create blueprint for [goal]` - Create a new blueprint
- `create workpiece for [task]` - Create a new workpiece
- `complete [workpiece]` - Mark workpiece as complete
- `status` - Show current system state
- `analytics` - Show performance metrics
- `show gauges` - Display metric gauges
- `quench` / `override` - Emergency stop all autonomy
- `help` - Show available commands
- `exit` / `quit` - Exit the system

### Natural Language Examples
- "I want to learn machine learning"
- "What should I work on next?"
- "Show me my progress"
- "Help me organize my tasks"
- "How am I doing?"

---

## 🔍 What to Look For During Testing

### Success Indicators:
✅ System responds quickly (< 1 second)
✅ Responses are contextual and relevant
✅ Data persists between sessions
✅ Autonomy level changes logically
✅ No crashes or errors
✅ Metrics calculate correctly
✅ UI/UX is smooth and intuitive

### Potential Issues:
⚠️ Slow response times
⚠️ Data loss between sessions
⚠️ Incorrect autonomy level changes
⚠️ Unhandled errors or crashes
⚠️ Missing or incorrect metrics

---

## 📁 Data Storage

All data is stored in:
- **Location**: `./data/{operator_id}_tasksmith.json`
- **Backups**: `./data/backups/`
- **Format**: Encrypted JSON

To reset your data:
```bash
rm data/default_tasksmith.json
```

---

## 🐛 Troubleshooting

### Issue: "Module not found" error
**Solution:**
```bash
pip3 install flask
```

### Issue: Web interface won't start
**Solution:**
```bash
# Check if port 5000 is available
lsof -i :5000

# Or use a different port
python3 -m src.web --port 8080
```

### Issue: Data corruption
**Solution:**
```bash
# Restore from backup
cp data/backups/default_backup_LATEST.json data/default_tasksmith.json
```

---

## 📈 Expected Test Results

After running all tests, you should see:
- ✅ 8/8 Feature tests passing
- ✅ All autonomy levels functional
- ✅ NLP handling typos correctly
- ✅ Complete goal lifecycle working
- ✅ Safety mechanisms active
- ✅ Analytics calculating properly
- ✅ Web interface responsive
- ✅ Error handling graceful

---

## 🎯 Next Steps After Testing

1. **Customize for your needs**: Adjust autonomy settings
2. **Set up integrations**: Email notifications, calendar sync
3. **Create your blueprints**: Add your real goals
4. **Track your progress**: Use daily for best results
5. **Review analytics**: Weekly performance reviews

---

## 📝 Testing Notes Template

Use this to document your testing:

```
TEST DATE: ___________
TESTER: ___________

FEATURE TESTED: ___________
STEPS PERFORMED:
1. 
2. 
3. 

EXPECTED RESULT:


ACTUAL RESULT:


STATUS: [ ] PASS  [ ] FAIL

NOTES:


```

---

## 🤝 Support & Documentation

- **Architecture**: See ARCHITECTURE.md
- **Data Models**: See DATA_MODELS.md
- **Safety Rules**: See SAFETY_VALIDATION.md
- **User Guide**: See docs/user_guide.md
- **Developer Guide**: See docs/developer_guide.md

---

**Ready to start testing? Run the demo first:**
```bash
python3 TASKSMITH_DEMO.py
```

🤖 **TASKSMITH - Quietly shaping your day, one honest metric at a time**
