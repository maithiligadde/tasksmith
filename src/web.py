#!/usr/bin/env python3
"""
TASKSMITH Web Interface

Modern web-based interface with light/dark mode support, built with Flask.
Provides comprehensive UI for managing workpieces, blueprints, and system monitoring.
"""

import os
from datetime import datetime, timezone
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from typing import Dict, Any, Optional

from .engine import TasksmithEngine
from .integrations import IntegrationManager


class TasksmithWeb:
    """Web interface for TASKSMITH."""

    def __init__(self, operator_id: str = "default", data_dir: str = "data"):
        self.operator_id = operator_id
        self.engine = TasksmithEngine(operator_id, data_dir)
        self.integration_manager = IntegrationManager()

        # Initialize Flask app
        self.app = Flask(__name__,
                        template_folder=self._get_template_dir(),
                        static_folder=self._get_static_dir())
        self.app.secret_key = os.environ.get('TASKSMITH_SECRET_KEY', 'dev-secret-key')

        # Register routes
        self._register_routes()

        # Theme support
        self.themes = ['light', 'dark']

    def _get_template_dir(self) -> str:
        """Get template directory path."""
        return os.path.join(os.path.dirname(__file__), 'templates')

    def _get_static_dir(self) -> str:
        """Get static files directory path."""
        return os.path.join(os.path.dirname(__file__), 'static')

    def _register_routes(self):
        """Register Flask routes."""

        @self.app.route('/')
        def index():
            """Main dashboard."""
            theme = session.get('theme', 'light')
            data = self._get_dashboard_data()
            return render_template('index.html', **data, theme=theme)

        @self.app.route('/workpieces')
        def workpieces():
            """Workpieces management page."""
            theme = session.get('theme', 'light')
            workpieces_data = self._get_workpieces_data()
            return render_template('workpieces.html', **workpieces_data, theme=theme)

        @self.app.route('/blueprints')
        def blueprints():
            """Blueprints management page."""
            theme = session.get('theme', 'light')
            blueprints_data = self._get_blueprints_data()
            return render_template('blueprints.html', **blueprints_data, theme=theme)

        @self.app.route('/analytics')
        def analytics():
            """Analytics and gauges page."""
            theme = session.get('theme', 'light')
            analytics_data = self._get_analytics_data()
            return render_template('analytics.html', **analytics_data, theme=theme)

        @self.app.route('/settings')
        def settings():
            """Settings page."""
            theme = session.get('theme', 'light')
            settings_data = self._get_settings_data()
            return render_template('settings.html', **settings_data, theme=theme)

        # API Routes
        @self.app.route('/api/chat', methods=['POST'])
        def chat():
            """Handle chat messages."""
            data = request.get_json()
            message = data.get('message', '')

            if not message:
                return jsonify({'error': 'No message provided'}), 400

            try:
                response = self.engine.process_operator_input(message)
                return jsonify({
                    'response': response,
                    'autonomy_level': self.engine.current_autonomy_level.value
                })
            except Exception as e:
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/workpieces', methods=['GET'])
        def get_workpieces():
            """Get workpieces data."""
            workpieces_list = []
            for wp in self.engine.data.workpieces.values():
                workpieces_list.append({
                    'id': wp.id,
                    'title': wp.title,
                    'description': wp.description,
                    'status': wp.status.value,
                    'priority': wp.priority,
                    'deadline': wp.deadline.isoformat() if wp.deadline else None,
                    'estimated_effort': wp.estimated_effort,
                    'actual_effort': wp.actual_effort,
                    'energy_requirement': wp.energy_requirement.value
                })

            return jsonify({'workpieces': workpieces_list})

        @self.app.route('/api/workpieces/<workpiece_id>/complete', methods=['POST'])
        def complete_workpiece(workpiece_id):
            """Mark workpiece as completed."""
            if workpiece_id not in self.engine.data.workpieces:
                return jsonify({'error': 'Workpiece not found'}), 404

            workpiece = self.engine.data.workpieces[workpiece_id]
            workpiece.status = workpiece.status.COMPLETED
            workpiece.completed_at = datetime.now(timezone.utc)
            workpiece.actual_effort = workpiece.estimated_effort  # Simplified
            workpiece.update_timestamp()

            self.engine.storage.save_data(self.engine.data)

            return jsonify({'status': 'success'})

        @self.app.route('/api/blueprints', methods=['GET', 'POST'])
        def handle_blueprints():
            """Get or create blueprints."""
            if request.method == 'GET':
                blueprints_list = []
                for bp in self.engine.data.blueprints.values():
                    blueprints_list.append({
                        'id': bp.id,
                        'title': bp.title,
                        'description': bp.description,
                        'priority': bp.priority.value,
                        'status': bp.status.value,
                        'deadline': bp.deadline.isoformat() if bp.deadline else None
                    })
                return jsonify({'blueprints': blueprints_list})

            elif request.method == 'POST':
                data = request.get_json()
                title = data.get('title', '').strip()

                if not title:
                    return jsonify({'error': 'Title is required'}), 400

                # Create blueprint via engine
                response = self.engine.process_operator_input(f"create blueprint for {title}")
                return jsonify({'response': response})

        @self.app.route('/api/analytics', methods=['GET'])
        def get_analytics():
            """Get analytics data."""
            return jsonify(self._get_analytics_data())

        @self.app.route('/api/theme/<theme>', methods=['POST'])
        def set_theme(theme):
            """Set user theme preference."""
            if theme not in self.themes:
                return jsonify({'error': 'Invalid theme'}), 400

            session['theme'] = theme
            return jsonify({'status': 'success', 'theme': theme})

        @self.app.route('/api/autonomous-cycle', methods=['POST'])
        def run_cycle():
            """Run an autonomous cycle."""
            try:
                actions = self.engine.run_autonomous_cycle()
                return jsonify({
                    'actions': actions,
                    'autonomy_level': self.engine.current_autonomy_level.value
                })
            except Exception as e:
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/quench', methods=['POST'])
        def quench():
            """Quench autonomous actions."""
            try:
                response = self.engine.process_operator_input("quench")
                return jsonify({
                    'response': response,
                    'autonomy_level': self.engine.current_autonomy_level.value
                })
            except Exception as e:
                return jsonify({'error': str(e)}), 500

    def _get_dashboard_data(self) -> Dict[str, Any]:
        """Get data for main dashboard."""
        current_time = datetime.now(timezone.utc)

        # Helper function to get status value
        def get_status(workpiece):
            return workpiece.status.value if hasattr(workpiece.status, 'value') else workpiece.status

        # Calculate summary stats
        active_workpieces = len([w for w in self.engine.data.workpieces.values()
                                if get_status(w) != 'COMPLETED'])
        completed_today = len([w for w in self.engine.data.workpieces.values()
                              if w.completed_at and w.completed_at.date() == current_time.date()])
        overdue = len([w for w in self.engine.data.workpieces.values()
                      if w.deadline and w.deadline < current_time and get_status(w) != 'COMPLETED'])

        # Get recent decision logs
        recent_decisions = sorted(
            self.engine.data.decision_logs.values(),
            key=lambda x: x.timestamp,
            reverse=True
        )[:5]

        return {
            'operator_id': self.operator_id,
            'autonomy_level': self.engine.current_autonomy_level if isinstance(self.engine.current_autonomy_level, str) else self.engine.current_autonomy_level.value,
            'active_workpieces': active_workpieces,
            'completed_today': completed_today,
            'overdue_workpieces': overdue,
            'total_blueprints': len(self.engine.data.blueprints),
            'recent_decisions': [
                {
                    'type': d.decision_type if isinstance(d.decision_type, str) else d.decision_type.value,
                    'reasoning': d.reasoning[:100] + '...' if len(d.reasoning) > 100 else d.reasoning,
                    'timestamp': d.timestamp.isoformat(),
                    'confidence': d.confidence_score
                } for d in recent_decisions
            ]
        }

    def _get_workpieces_data(self) -> Dict[str, Any]:
        """Get data for workpieces page."""
        workpieces_by_status = {
            'planned': [],
            'in_progress': [],
            'completed': [],
            'abandoned': [],
            'blocked': []
        }

        for wp in self.engine.data.workpieces.values():
            status_key = wp.status.value.lower().replace('_', '_')
            workpieces_by_status[status_key].append({
                'id': wp.id,
                'title': wp.title,
                'description': wp.description,
                'priority': wp.priority,
                'deadline': wp.deadline.isoformat() if wp.deadline else None,
                'estimated_effort': wp.estimated_effort,
                'actual_effort': wp.actual_effort,
                'energy_requirement': wp.energy_requirement.value,
                'blueprint_id': wp.blueprint_id
            })

        return {'workpieces_by_status': workpieces_by_status}

    def _get_blueprints_data(self) -> Dict[str, Any]:
        """Get data for blueprints page."""
        blueprints_list = []
        for bp in self.engine.data.blueprints.values():
            # Count associated workpieces
            workpiece_count = len([w for w in self.engine.data.workpieces.values()
                                  if w.blueprint_id == bp.id])

            blueprints_list.append({
                'id': bp.id,
                'title': bp.title,
                'description': bp.description,
                'priority': bp.priority.value,
                'status': bp.status.value,
                'deadline': bp.deadline.isoformat() if bp.deadline else None,
                'workpiece_count': workpiece_count,
                'tags': bp.tags
            })

        return {'blueprints': blueprints_list}

    def _get_analytics_data(self) -> Dict[str, Any]:
        """Get analytics and gauge data."""
        # Get latest gauges
        gauges = {}
        for gauge in self.engine.data.gauges.values():
            key = f"{gauge.metric_type.value}_{gauge.period}"
            if key not in gauges or gauge.calculated_at > gauges[key]['calculated_at']:
                gauges[key] = {
                    'value': gauge.value,
                    'baseline': gauge.baseline,
                    'threshold': gauge.threshold,
                    'status': gauge.status.value,
                    'calculated_at': gauge.calculated_at.isoformat()
                }

        # Get performance trends (last 30 days)
        current_time = datetime.now(timezone.utc)
        recent_gauges = [g for g in self.engine.data.gauges.values()
                        if (current_time - g.calculated_at).days <= 30]

        velocity_trend = [g.value for g in recent_gauges
                         if g.metric_type.value == 'VELOCITY'][-10:]  # Last 10 readings
        consistency_trend = [g.value for g in recent_gauges
                            if g.metric_type.value == 'CONSISTENCY'][-10:]

        return {
            'gauges': gauges,
            'velocity_trend': velocity_trend,
            'consistency_trend': consistency_trend,
            'total_decisions': len(self.engine.data.decision_logs),
            'total_workpieces': len(self.engine.data.workpieces),
            'total_blueprints': len(self.engine.data.blueprints)
        }

    def _get_settings_data(self) -> Dict[str, Any]:
        """Get settings page data."""
        return {
            'operator_id': self.operator_id,
            'available_integrations': self.integration_manager.list_available_integrations(),
            'autonomy_level': self.engine.current_autonomy_level if isinstance(self.engine.current_autonomy_level, str) else self.engine.current_autonomy_level.value,
            'storage_stats': self.engine.storage.get_storage_stats()
        }

    def run(self, host: str = '127.0.0.1', port: int = 5000, debug: bool = False):
        """Run the web application."""
        print("TASKSMITH Web Interface")
        print(f"URL: http://{host}:{port}")
        print(f"Operator: {self.operator_id}")
        print("Theme: light (can be changed in browser)")
        print("=" * 50)

        self.app.run(host=host, port=port, debug=debug)


# HTML Templates (would be in templates/ directory)
INDEX_TEMPLATE = """
<!DOCTYPE html>
<html lang="en" data-theme="{{ theme }}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TASKSMITH - Dashboard</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <nav class="navbar">
        <div class="nav-brand">
            <h1>TASKSMITH</h1>
        </div>
        <div class="nav-controls">
            <button id="theme-toggle" class="theme-toggle">
                {% if theme == 'light' %}[Dark]{% else %}[Light]{% endif %}
            </button>
            <span class="autonomy-badge">Level: {{ autonomy_level }}</span>
        </div>
    </nav>

    <main class="dashboard">
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Active Workpieces</h3>
                <div class="stat-value">{{ active_workpieces }}</div>
            </div>
            <div class="stat-card">
                <h3>Completed Today</h3>
                <div class="stat-value">{{ completed_today }}</div>
            </div>
            <div class="stat-card">
                <h3>Overdue</h3>
                <div class="stat-value">{{ overdue_workpieces }}</div>
            </div>
            <div class="stat-card">
                <h3>Total Blueprints</h3>
                <div class="stat-value">{{ total_blueprints }}</div>
            </div>
        </div>

        <div class="recent-activity">
            <h2>Recent Decisions</h2>
            <div class="activity-list">
                {% for decision in recent_decisions %}
                <div class="activity-item">
                    <div class="activity-type">{{ decision.type }}</div>
                    <div class="activity-content">{{ decision.reasoning }}</div>
                    <div class="activity-meta">
                        Confidence: {{ "%.1f"|format(decision.confidence * 100) }}%
                        • {{ decision.timestamp }}
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>

        <div class="chat-section">
            <h2>Chat with TASKSMITH</h2>
            <div id="chat-messages" class="chat-messages"></div>
            <div class="chat-input">
                <input type="text" id="chat-input" placeholder="Type your message..." />
                <button id="send-button">Send</button>
            </div>
        </div>
    </main>

    <script src="{{ url_for('static', filename='js/dashboard.js') }}"></script>
</body>
</html>
"""

CSS_STYLES = """
:root {
    --bg-color: #ffffff;
    --text-color: #333333;
    --card-bg: #f8f9fa;
    --border-color: #e9ecef;
    --accent-color: #007bff;
    --success-color: #28a745;
    --warning-color: #ffc107;
    --danger-color: #dc3545;
}

[data-theme="dark"] {
    --bg-color: #1a1a1a;
    --text-color: #ffffff;
    --card-bg: #2d2d2d;
    --border-color: #404040;
    --accent-color: #4dabf7;
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background-color: var(--bg-color);
    color: var(--text-color);
    transition: background-color 0.3s, color 0.3s;
}

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1rem 2rem;
    background-color: var(--card-bg);
    border-bottom: 1px solid var(--border-color);
}

.autonomy-badge {
    padding: 0.5rem 1rem;
    background-color: var(--accent-color);
    color: white;
    border-radius: 20px;
    font-size: 0.9rem;
}

.theme-toggle {
    background: none;
    border: none;
    font-size: 1.5rem;
    cursor: pointer;
    padding: 0.5rem;
    border-radius: 50%;
    transition: background-color 0.2s;
}

.theme-toggle:hover {
    background-color: var(--border-color);
}

.dashboard {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 1rem;
    margin-bottom: 2rem;
}

.stat-card {
    background-color: var(--card-bg);
    padding: 1.5rem;
    border-radius: 8px;
    border: 1px solid var(--border-color);
    text-align: center;
}

.stat-card h3 {
    margin-bottom: 0.5rem;
    color: var(--text-color);
    opacity: 0.8;
}

.stat-value {
    font-size: 2.5rem;
    font-weight: bold;
    color: var(--accent-color);
}

.recent-activity, .chat-section {
    background-color: var(--card-bg);
    padding: 1.5rem;
    border-radius: 8px;
    border: 1px solid var(--border-color);
    margin-bottom: 2rem;
}

.activity-list {
    margin-top: 1rem;
}

.activity-item {
    padding: 1rem;
    border-bottom: 1px solid var(--border-color);
}

.activity-item:last-child {
    border-bottom: none;
}

.activity-type {
    font-weight: bold;
    color: var(--accent-color);
    margin-bottom: 0.5rem;
}

.activity-meta {
    font-size: 0.8rem;
    opacity: 0.7;
    margin-top: 0.5rem;
}

.chat-messages {
    height: 300px;
    overflow-y: auto;
    border: 1px solid var(--border-color);
    border-radius: 4px;
    padding: 1rem;
    margin-bottom: 1rem;
    background-color: var(--bg-color);
}

.chat-input {
    display: flex;
    gap: 0.5rem;
}

#chat-input {
    flex: 1;
    padding: 0.75rem;
    border: 1px solid var(--border-color);
    border-radius: 4px;
    background-color: var(--bg-color);
    color: var(--text-color);
}

button {
    padding: 0.75rem 1.5rem;
    background-color: var(--accent-color);
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    transition: background-color 0.2s;
}

button:hover {
    background-color: #0056b3;
}
"""

JS_DASHBOARD = """
document.addEventListener('DOMContentLoaded', function() {
    const chatInput = document.getElementById('chat-input');
    const sendButton = document.getElementById('send-button');
    const chatMessages = document.getElementById('chat-messages');
    const themeToggle = document.getElementById('theme-toggle');

    // Theme toggle
    themeToggle.addEventListener('click', function() {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'light' ? 'dark' : 'light';

        fetch(`/api/theme/${newTheme}`, { method: 'POST' })
            .then(response => response.json())
            .then(data => {
                document.documentElement.setAttribute('data-theme', newTheme);
                themeToggle.textContent = newTheme === 'light' ? '[Dark]' : '[Light]';
                localStorage.setItem('theme', newTheme);
            });
    });

    // Load saved theme
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    themeToggle.textContent = savedTheme === 'light' ? '[Dark]' : '[Light]';

    // Chat functionality
    function sendMessage() {
        const message = chatInput.value.trim();
        if (!message) return;

        // Add user message
        addMessage('You', message, 'user');
        chatInput.value = '';

        // Send to API
        fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message })
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                addMessage('TASKSMITH', data.error, 'error');
            } else {
                addMessage('TASKSMITH', data.response, 'assistant');
                updateAutonomyLevel(data.autonomy_level);
            }
        })
        .catch(error => {
            addMessage('TASKSMITH', 'Error: ' + error.message, 'error');
        });
    }

    function addMessage(sender, message, type) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message message-${type}`;
        messageDiv.innerHTML = `<strong>${sender}:</strong> ${message}`;
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function updateAutonomyLevel(level) {
        const badge = document.querySelector('.autonomy-badge');
        if (badge) {
            badge.textContent = `Level: ${level}`;
        }
    }

    sendButton.addEventListener('click', sendMessage);
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
});
"""


def create_web_app(operator_id: str = "default", data_dir: str = "data") -> Flask:
    """Create and configure the TASKSMITH web application."""
    web_interface = TasksmithWeb(operator_id, data_dir)
    return web_interface.app


if __name__ == "__main__":
    # Create templates directory and files
    templates_dir = os.path.join(os.path.dirname(__file__), 'templates')
    static_dir = os.path.join(os.path.dirname(__file__), 'static')
    css_dir = os.path.join(static_dir, 'css')
    js_dir = os.path.join(static_dir, 'js')

    os.makedirs(templates_dir, exist_ok=True)
    os.makedirs(css_dir, exist_ok=True)
    os.makedirs(js_dir, exist_ok=True)

    # Write template and static files with UTF-8 encoding
    with open(os.path.join(templates_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(INDEX_TEMPLATE)

    with open(os.path.join(css_dir, 'style.css'), 'w', encoding='utf-8') as f:
        f.write(CSS_STYLES)

    with open(os.path.join(js_dir, 'dashboard.js'), 'w', encoding='utf-8') as f:
        f.write(JS_DASHBOARD)

    # Run the web interface
    web = TasksmithWeb()
    web.run(debug=True)
