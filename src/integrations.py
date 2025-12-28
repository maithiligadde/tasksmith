"""
TASKSMITH Integration Layer

Handles external system integrations including calendar, email, and task management systems.
All integrations respect safety boundaries and require explicit operator permission.
"""

import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Protocol
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class IntegrationError(Exception):
    """Base exception for integration operations."""
    pass


class PermissionDeniedError(IntegrationError):
    """Raised when integration access is not permitted."""
    pass


class IntegrationProtocol(Protocol):
    """Protocol for integration implementations."""

    def is_available(self) -> bool:
        """Check if integration is available and configured."""
        ...

    def authenticate(self) -> bool:
        """Authenticate with the external service."""
        ...

    def sync_data(self, direction: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sync data with external service."""
        ...


@dataclass
class IntegrationConfig:
    """Configuration for external integrations."""
    service_name: str
    enabled: bool = False
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    base_url: Optional[str] = None
    permissions: List[str] = None  # read, write, sync

    def __post_init__(self):
        if self.permissions is None:
            self.permissions = []


class BaseIntegration(ABC):
    """Base class for all integrations."""

    def __init__(self, config: IntegrationConfig):
        self.config = config
        self.authenticated = False

    def is_available(self) -> bool:
        """Check if integration is configured and available."""
        return (
            self.config.enabled and
            bool(self.config.api_key) and
            'read' in self.config.permissions
        )

    def authenticate(self) -> bool:
        """Authenticate with the service."""
        if not self.is_available():
            return False

        try:
            self.authenticated = self._perform_authentication()
            return self.authenticated
        except Exception as e:
            logger.error(f"Authentication failed for {self.config.service_name}: {e}")
            return False

    @abstractmethod
    def _perform_authentication(self) -> bool:
        """Perform service-specific authentication."""
        pass

    def sync_data(self, direction: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sync data with external service."""
        if not self.authenticated:
            raise PermissionDeniedError("Not authenticated")

        if direction not in ['push', 'pull', 'sync']:
            raise ValueError(f"Invalid sync direction: {direction}")

        try:
            if direction == 'push':
                return self._push_data(data)
            elif direction == 'pull':
                return self._pull_data(data)
            else:  # sync
                return self._sync_data(data)
        except Exception as e:
            logger.error(f"Sync failed for {self.config.service_name}: {e}")
            raise IntegrationError(f"Sync failed: {e}") from e

    @abstractmethod
    def _push_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Push data to external service."""
        pass

    @abstractmethod
    def _pull_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Pull data from external service."""
        pass

    @abstractmethod
    def _sync_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Bidirectional sync with external service."""
        pass


class CalendarIntegration(BaseIntegration):
    """Google Calendar integration for scheduling workpieces."""

    def _perform_authentication(self) -> bool:
        """Authenticate with Google Calendar API."""
        # Placeholder - would implement OAuth2 flow
        # In production, this would use google-api-python-client
        logger.info("Google Calendar authentication would be implemented here")
        return True

    def _push_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create calendar events for workpieces."""
        workpieces = data.get('workpieces', [])

        created_events = []
        for workpiece in workpieces:
            # Placeholder - would create Google Calendar events
            event = {
                'id': f"tasksmith_{workpiece['id']}",
                'summary': workpiece['title'],
                'description': f"TASKSMITH workpiece: {workpiece.get('description', '')}",
                'start': {'dateTime': workpiece['deadline'].isoformat()},
                'end': {'dateTime': workpiece['deadline'].isoformat()},
            }
            created_events.append(event)
            logger.info(f"Would create calendar event: {workpiece['title']}")

        return {'created_events': created_events, 'status': 'success'}

    def _pull_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Pull calendar events and convert to workpieces."""
        # Placeholder - would fetch Google Calendar events
        pulled_events = []
        logger.info("Would pull calendar events and convert to workpieces")

        return {'events': pulled_events, 'status': 'success'}

    def _sync_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sync workpieces with calendar events."""
        push_result = self._push_data(data)
        pull_result = self._pull_data(data)

        return {
            'push_result': push_result,
            'pull_result': pull_result,
            'status': 'success'
        }


class EmailIntegration(BaseIntegration):
    """Email integration for notifications and summaries."""

    def _perform_authentication(self) -> bool:
        """Authenticate with email service."""
        # Placeholder - would implement SMTP/IMAP authentication
        logger.info("Email authentication would be implemented here")
        return True

    def _push_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Send email notifications."""
        notifications = data.get('notifications', [])

        sent_emails = []
        for notification in notifications:
            # Placeholder - would send actual emails
            email = {
                'to': notification.get('recipient', 'user@example.com'),
                'subject': notification.get('subject', 'TASKSMITH Notification'),
                'body': notification.get('message', ''),
                'type': notification.get('type', 'summary')
            }
            sent_emails.append(email)
            logger.info(f"Would send email: {email['subject']}")

        return {'sent_emails': sent_emails, 'status': 'success'}

    def _pull_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Pull email responses (limited functionality)."""
        # Email pulling is not typically needed for TASKSMITH
        return {'emails': [], 'status': 'success'}

    def _sync_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Send scheduled email summaries."""
        current_time = datetime.now(timezone.utc)

        # Generate daily summary
        daily_summary = {
            'recipient': data.get('operator_email', 'user@example.com'),
            'subject': f"TASKSMITH Daily Summary - {current_time.date()}",
            'message': self._generate_daily_summary(data),
            'type': 'daily_summary'
        }

        return self._push_data({'notifications': [daily_summary]})

    def _generate_daily_summary(self, data: Dict[str, Any]) -> str:
        """Generate daily email summary."""
        workpieces = data.get('workpieces', [])
        completed_today = [w for w in workpieces
                          if w.get('completed_at') and
                          datetime.fromisoformat(w['completed_at']).date() == datetime.now(timezone.utc).date()]

        summary = f"""
TASKSMITH Daily Summary
Date: {datetime.now(timezone.utc).date()}

Completed Workpieces: {len(completed_today)}
Active Workpieces: {len([w for w in workpieces if w.get('status') != 'COMPLETED'])}
Autonomy Level: {data.get('autonomy_level', 'OBSERVE')}

Work Completed Today:
"""

        for workpiece in completed_today[:5]:  # Show up to 5
            summary += f"- {workpiece['title']}\n"

        return summary


class TaskManagementIntegration(BaseIntegration):
    """Integration with external task management systems (Todoist, Trello, etc.)."""

    def _perform_authentication(self) -> bool:
        """Authenticate with task management service."""
        # Placeholder - would implement service-specific authentication
        logger.info(f"{self.config.service_name} authentication would be implemented here")
        return True

    def _push_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Push workpieces to external task system."""
        workpieces = data.get('workpieces', [])

        created_tasks = []
        for workpiece in workpieces:
            # Placeholder - would create tasks in external system
            task = {
                'id': f"tasksmith_{workpiece['id']}",
                'title': workpiece['title'],
                'description': workpiece.get('description', ''),
                'due_date': workpiece['deadline'].isoformat() if workpiece.get('deadline') else None,
                'priority': workpiece.get('priority', 5)
            }
            created_tasks.append(task)
            logger.info(f"Would create task in {self.config.service_name}: {workpiece['title']}")

        return {'created_tasks': created_tasks, 'status': 'success'}

    def _pull_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Pull tasks from external system."""
        # Placeholder - would fetch tasks from external system
        pulled_tasks = []
        logger.info(f"Would pull tasks from {self.config.service_name}")

        return {'tasks': pulled_tasks, 'status': 'success'}

    def _sync_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sync workpieces with external tasks."""
        push_result = self._push_data(data)
        pull_result = self._pull_data(data)

        return {
            'push_result': push_result,
            'pull_result': pull_result,
            'status': 'success'
        }


class IntegrationManager:
    """Manages all external integrations."""

    def __init__(self):
        self.integrations: Dict[str, BaseIntegration] = {}
        self.configs: Dict[str, IntegrationConfig] = {}

    def register_integration(self, name: str, integration: BaseIntegration) -> None:
        """Register an integration."""
        self.integrations[name] = integration
        self.configs[name] = integration.config
        logger.info(f"Registered integration: {name}")

    def get_integration(self, name: str) -> Optional[BaseIntegration]:
        """Get an integration by name."""
        return self.integrations.get(name)

    def list_available_integrations(self) -> List[str]:
        """List names of available integrations."""
        return [name for name, integration in self.integrations.items()
                if integration.is_available()]

    def authenticate_all(self) -> Dict[str, bool]:
        """Authenticate all configured integrations."""
        results = {}
        for name, integration in self.integrations.items():
            if integration.config.enabled:
                results[name] = integration.authenticate()
            else:
                results[name] = False
        return results

    def sync_with_service(self, service_name: str, direction: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sync data with a specific service."""
        integration = self.get_integration(service_name)
        if not integration:
            raise IntegrationError(f"Integration not found: {service_name}")

        if not integration.is_available():
            raise PermissionDeniedError(f"Integration not available: {service_name}")

        return integration.sync_data(direction, data)

    def send_notification(self, notification_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Send notifications through available integrations."""
        results = {}

        # Send email notifications if available
        email_integration = self.get_integration('email')
        if email_integration and email_integration.is_available():
            try:
                results['email'] = email_integration.sync_data('push', {
                    'notifications': [{
                        'type': notification_type,
                        'recipient': data.get('operator_email'),
                        'subject': data.get('subject', f'TASKSMITH {notification_type.title()}'),
                        'message': data.get('message', '')
                    }]
                })
            except Exception as e:
                results['email'] = {'error': str(e)}

        # Could extend to push notifications, Slack, etc.

        return results


# Factory functions for creating integrations
def create_calendar_integration(config: IntegrationConfig) -> CalendarIntegration:
    """Create calendar integration instance."""
    return CalendarIntegration(config)


def create_email_integration(config: IntegrationConfig) -> EmailIntegration:
    """Create email integration instance."""
    return EmailIntegration(config)


def create_task_integration(service_name: str, config: IntegrationConfig) -> TaskManagementIntegration:
    """Create task management integration instance."""
    return TaskManagementIntegration(config)


# Default integration configurations (would be loaded from config files)
DEFAULT_INTEGRATIONS = {
    'google_calendar': IntegrationConfig(
        service_name='google_calendar',
        enabled=False,
        permissions=['read', 'write']
    ),
    'outlook_calendar': IntegrationConfig(
        service_name='outlook_calendar',
        enabled=False,
        permissions=['read', 'write']
    ),
    'email': IntegrationConfig(
        service_name='email',
        enabled=False,
        permissions=['write']
    ),
    'todoist': IntegrationConfig(
        service_name='todoist',
        enabled=False,
        permissions=['read', 'write', 'sync']
    ),
    'trello': IntegrationConfig(
        service_name='trello',
        enabled=False,
        permissions=['read', 'write', 'sync']
    )
}
