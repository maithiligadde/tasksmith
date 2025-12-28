# TASKSMITH API Reference

## Overview

TASKSMITH provides a REST API for programmatic access to all features. The API is primarily used by the web interface but can be integrated with external applications.

**Base URL:** `http://localhost:5000/api`

**Authentication:** None required (local application)

**Content Type:** `application/json`

---

## Chat API

### Send Message
Interact with TASKSMITH through natural language.

**Endpoint:** `POST /api/chat`

**Request:**
```json
{
  "message": "create blueprint for learning Python"
}
```

**Response:**
```json
{
  "response": "Blueprint 'Learning Python' created successfully...",
  "autonomy_level": "OBSERVE"
}
```

**Error Response:**
```json
{
  "error": "No message provided"
}
```

---

## Workpieces API

### Get Workpieces
Retrieve all workpieces with optional filtering.

**Endpoint:** `GET /api/workpieces`

**Query Parameters:**
- `status` - Filter by status (PLANNED, IN_PROGRESS, COMPLETED, etc.)
- `blueprint_id` - Filter by blueprint
- `limit` - Maximum number of results (default: 50)

**Response:**
```json
{
  "workpieces": [
    {
      "id": "wp_123456",
      "title": "Complete Python tutorial",
      "description": "Chapter 3 exercises",
      "status": "IN_PROGRESS",
      "priority": 8,
      "deadline": "2025-12-30T17:00:00",
      "estimated_effort": 2.0,
      "actual_effort": null,
      "energy_requirement": "MEDIUM",
      "blueprint_id": "bp_789012"
    }
  ]
}
```

### Complete Workpiece
Mark a workpiece as completed.

**Endpoint:** `POST /api/workpieces/{workpiece_id}/complete`

**Response:**
```json
{
  "status": "success"
}
```

**Error Response:**
```json
{
  "error": "Workpiece not found"
}
```

---

## Blueprints API

### Get Blueprints
Retrieve all blueprints.

**Endpoint:** `GET /api/blueprints`

**Response:**
```json
{
  "blueprints": [
    {
      "id": "bp_789012",
      "title": "Learn Python",
      "description": "Master Python programming",
      "priority": "HIGH",
      "status": "ACTIVE",
      "deadline": null,
      "workpiece_count": 5,
      "tags": ["programming", "learning"]
    }
  ]
}
```

### Create Blueprint
Create a new blueprint via natural language.

**Endpoint:** `POST /api/blueprints`

**Request:**
```json
{
  "title": "Build mobile app"
}
```

**Response:**
```json
{
  "response": "Blueprint 'Build mobile app' created successfully..."
}
```

---

## Analytics API

### Get Analytics Data
Retrieve performance metrics and analytics.

**Endpoint:** `GET /api/analytics`

**Response:**
```json
{
  "gauges": {
    "velocity_weekly": {
      "value": 3.0,
      "baseline": 2.0,
      "threshold": 1.0,
      "status": "NORMAL",
      "calculated_at": "2025-12-25T12:00:00"
    }
  },
  "velocity_trend": [2.0, 3.0, 2.5, 3.0],
  "consistency_trend": [0.8, 0.7, 0.9, 0.8],
  "total_decisions": 45,
  "total_workpieces": 23,
  "total_blueprints": 5
}
```

---

## Theme API

### Set Theme
Change the user interface theme.

**Endpoint:** `POST /api/theme/{theme}`

**Valid Themes:** `light`, `dark`

**Response:**
```json
{
  "status": "success",
  "theme": "dark"
}
```

**Error Response:**
```json
{
  "error": "Invalid theme"
}
```

---

## Autonomous Cycle API

### Run Autonomous Cycle
Trigger an autonomous decision-making cycle.

**Endpoint:** `POST /api/autonomous-cycle`

**Response:**
```json
{
  "actions": [
    "Calculated performance gauges",
    "Detected procrastination pattern",
    "Transitioned to SUGGEST level"
  ],
  "autonomy_level": "SUGGEST"
}
```

---

## Quench API

### Quench Autonomy
Immediately stop all autonomous actions.

**Endpoint:** `POST /api/quench`

**Response:**
```json
{
  "response": "TASKSMITH autonomy quenched...",
  "autonomy_level": "OBSERVE"
}
```

---

## HTTP Status Codes

- **200 OK** - Request successful
- **400 Bad Request** - Invalid request data
- **404 Not Found** - Resource not found
- **500 Internal Server Error** - Server error

---

## Error Handling

All API errors return a JSON response with an `error` field:

```json
{
  "error": "Description of the error"
}
```

---

## Rate Limiting

- No rate limiting implemented (local application)
- Consider implementing if exposing API externally

---

## Data Types

### Workpiece Status
- `PLANNED` - Not yet started
- `IN_PROGRESS` - Currently being worked on
- `COMPLETED` - Finished successfully
- `ABANDONED` - Cancelled or abandoned
- `BLOCKED` - Waiting on dependencies

### Blueprint Priority
- `LOW` - Nice to have
- `MEDIUM` - Should do
- `HIGH` - Important
- `CRITICAL` - Must do

### Autonomy Levels
- `OBSERVE` - Monitoring only
- `SUGGEST` - Providing recommendations
- `ACT` - Executing reversible actions
- `ESCALATE` - Sending heat checks
- `REQUIRE_CONFIRMATION` - Requesting approval

### Gauge Status
- `NORMAL` - Within acceptable range
- `WARNING` - Approaching threshold
- `CRITICAL` - Exceeded threshold

---

## SDK Examples

### Python Client

```python
import requests

class TasksmithClient:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url

    def send_message(self, message):
        response = requests.post(
            f"{self.base_url}/api/chat",
            json={"message": message}
        )
        return response.json()

    def get_workpieces(self):
        response = requests.get(f"{self.base_url}/api/workpieces")
        return response.json()

    def complete_workpiece(self, workpiece_id):
        response = requests.post(
            f"{self.base_url}/api/workpieces/{workpiece_id}/complete"
        )
        return response.json()

# Usage
client = TasksmithClient()
result = client.send_message("create blueprint for writing a book")
print(result['response'])
```

### JavaScript Client

```javascript
class TasksmithAPI {
    constructor(baseURL = 'http://localhost:5000') {
        this.baseURL = baseURL;
    }

    async sendMessage(message) {
        const response = await fetch(`${this.baseURL}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message })
        });
        return await response.json();
    }

    async getWorkpieces() {
        const response = await fetch(`${this.baseURL}/api/workpieces`);
        return await response.json();
    }

    async completeWorkpiece(workpieceId) {
        const response = await fetch(
            `${this.baseURL}/api/workpieces/${workpieceId}/complete`,
            { method: 'POST' }
        );
        return await response.json();
    }
}

// Usage
const api = new TasksmithAPI();
const result = await api.sendMessage('status');
console.log(result.response);
```

---

## WebSocket Support

For real-time updates, consider implementing WebSocket support in future versions:

```javascript
// Client-side WebSocket connection (planned feature)
const ws = new WebSocket('ws://localhost:5000/ws');

// Listen for autonomy level changes
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === 'autonomy_changed') {
        updateAutonomyIndicator(data.level);
    }
};
```

---

## Versioning

API versioning follows semantic versioning:
- Current version: v1 (implied in URLs)
- Future versions: `/api/v2/...`

Breaking changes will result in new major versions.

---

## Security Considerations

Since TASKSMITH runs locally, the API has no built-in authentication. If exposing externally:

1. **Add Authentication:** Implement API keys or OAuth
2. **Enable HTTPS:** Use SSL/TLS certificates
3. **Rate Limiting:** Prevent abuse
4. **Input Validation:** Sanitize all inputs
5. **CORS:** Configure appropriately for web clients

---

## Monitoring and Logging

API requests are logged to the application logs. Monitor for:
- Response times
- Error rates
- Popular endpoints
- Client usage patterns

---

## Changelog

### v1.0.0
- Initial API release
- Basic CRUD operations for workpieces and blueprints
- Chat interface
- Theme switching
- Autonomous cycle triggers

---

*This API is primarily designed for local use. External exposure requires additional security measures.*
