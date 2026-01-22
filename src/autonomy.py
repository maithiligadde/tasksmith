"""
TASKSMITH Autonomy System

Implements all 5 autonomy levels with intelligent behaviors:
1. OBSERVE - Monitor and log (passive)
2. SUGGEST - Generate recommendations (active suggestions)
3. ACT - Execute reversible actions autonomously (autonomous execution)
4. ESCALATE - Send alerts for critical issues (proactive intervention)
5. REQUIRE_CONFIRMATION - Ask for approval (safety gate)
"""

from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from .models import (
    AutonomyLevel, Workpiece, Blueprint, WorkpieceStatus,
    BlueprintStatus, DecisionType, Action
)


def get_status_value(obj):
    """Helper function to get status value from either enum or string."""
    if hasattr(obj, 'value'):
        return obj.value
    return obj


@dataclass
class Suggestion:
    """A system-generated suggestion."""
    id: str
    type: str  # 'replan', 'priority_adjust', 'deadline_warning', etc.
    message: str
    confidence: float
    actions: List[Action]
    created_at: datetime
    expires_at: Optional[datetime] = None


@dataclass
class Escalation:
    """A system-generated escalation alert."""
    id: str
    severity: str  # 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'
    reason: str
    message: str
    workpiece_ids: List[str]
    created_at: datetime
    acknowledged: bool = False


class AutonomyEngine:
    """
    Core autonomy engine that implements all 5 levels.
    """
    
    def __init__(self, engine_ref):
        """Initialize with reference to main engine."""
        self.engine = engine_ref
        self.suggestions: List[Suggestion] = []
        self.escalations: List[Escalation] = []
        self.last_analysis: Optional[datetime] = None
    
    # ========================================
    # LEVEL 1: OBSERVE - Monitor and Log
    # ========================================
    
    def observe_state(self) -> Dict[str, Any]:
        """
        OBSERVE level: Monitor system state and return observations.
        Passive - no actions taken.
        """
        data = self.engine.data
        now = datetime.now(timezone.utc)
        
        observations = {
            'timestamp': now,
            'total_blueprints': len(data.blueprints),
            'active_blueprints': len([b for b in data.blueprints.values() 
                                     if get_status_value(b.status) == 'ACTIVE']),
            'total_workpieces': len(data.workpieces),
            'active_workpieces': len([w for w in data.workpieces.values() 
                                     if get_status_value(w.status) not in ['COMPLETED', 'ABANDONED']]),
            'completed_workpieces': len([w for w in data.workpieces.values() 
                                        if get_status_value(w.status) == 'COMPLETED']),
            'overdue_workpieces': len([w for w in data.workpieces.values() 
                                      if w.deadline < now and get_status_value(w.status) != 'COMPLETED']),
            'in_progress_workpieces': len([w for w in data.workpieces.values() 
                                          if get_status_value(w.status) == 'IN_PROGRESS']),
        }
        
        # Log observation
        self.engine._log_decision(
            DecisionType.MONITORING,
            AutonomyLevel.OBSERVE,
            f"State observed: {observations['active_workpieces']} active, "
            f"{observations['overdue_workpieces']} overdue",
            1.0,
            []
        )
        
        return observations
    
    # ========================================
    # LEVEL 2: SUGGEST - Generate Recommendations
    # ========================================
    
    def generate_suggestions(self) -> List[Suggestion]:
        """
        SUGGEST level: Analyze state and generate intelligent suggestions.
        Active suggestions but no autonomous actions.
        """
        data = self.engine.data
        now = datetime.now(timezone.utc)
        new_suggestions = []
        
        # Suggestion 1: Stalled workpieces (not started after 2 days)
        for wp in data.workpieces.values():
            if get_status_value(wp.status) == 'PLANNED':
                days_since_creation = (now - wp.created_at).days
                if days_since_creation >= 2:
                    suggestion = Suggestion(
                        id=f"suggest_{wp.id}_{now.timestamp()}",
                        type="start_workpiece",
                        message=f"Workpiece '{wp.title}' has been planned for {days_since_creation} days. "
                                f"Consider starting it soon (due: {wp.deadline.strftime('%Y-%m-%d')}).",
                        confidence=0.8,
                        actions=[Action(
                            type="UPDATE_STATUS",
                            target_id=wp.id,
                            description=f"Change '{wp.title}' to IN_PROGRESS",
                            parameters={'status': 'IN_PROGRESS'}
                        )],
                        created_at=now,
                        expires_at=now + timedelta(days=1)
                    )
                    new_suggestions.append(suggestion)
        
        # Suggestion 2: Overdue items need attention
        overdue = [w for w in data.workpieces.values() 
                  if w.deadline < now and get_status_value(w.status) not in ['COMPLETED', 'ABANDONED']]
        
        if overdue:
            overdue_list = ', '.join([f"'{w.title}'" for w in overdue[:3]])
            suggestion = Suggestion(
                id=f"suggest_overdue_{now.timestamp()}",
                type="address_overdue",
                message=f"You have {len(overdue)} overdue workpiece(s): {overdue_list}. "
                        f"Would you like to: (1) Extend deadlines, (2) Abandon, or (3) Complete them?",
                confidence=0.9,
                actions=[],  # Requires user decision
                created_at=now
            )
            new_suggestions.append(suggestion)
        
        # Suggestion 3: High effort items need breakdown
        high_effort = [w for w in data.workpieces.values()
                      if w.estimated_effort > 8.0 and get_status_value(w.status) == 'PLANNED']
        
        for wp in high_effort:
            suggestion = Suggestion(
                id=f"suggest_break_{wp.id}_{now.timestamp()}",
                type="break_down_task",
                message=f"Workpiece '{wp.title}' has high effort ({wp.estimated_effort}h). "
                        f"Consider breaking it into smaller sub-tasks for better tracking.",
                confidence=0.7,
                actions=[],
                created_at=now,
                expires_at=now + timedelta(days=2)
            )
            new_suggestions.append(suggestion)
        
        # Suggestion 4: No workpieces for blueprints
        for bp in data.blueprints.values():
            if get_status_value(bp.status) == 'ACTIVE':
                wp_count = len([w for w in data.workpieces.values() if w.blueprint_id == bp.id])
                if wp_count == 0:
                    suggestion = Suggestion(
                        id=f"suggest_add_wp_{bp.id}_{now.timestamp()}",
                        type="add_workpieces",
                        message=f"Blueprint '{bp.title}' has no workpieces. Add tasks to make progress!",
                        confidence=0.85,
                        actions=[],
                        created_at=now,
                        expires_at=now + timedelta(days=1)
                    )
                    new_suggestions.append(suggestion)
        
        # Store and log suggestions
        self.suggestions.extend(new_suggestions)
        
        if new_suggestions:
            self.engine._log_decision(
                DecisionType.MONITORING,
                AutonomyLevel.SUGGEST,
                f"Generated {len(new_suggestions)} suggestions",
                0.85,
                []
            )
        
        return new_suggestions
    
    # ========================================
    # LEVEL 3: ACT - Execute Reversible Actions
    # ========================================
    
    def execute_autonomous_actions(self) -> List[Action]:
        """
        ACT level: Execute reversible actions autonomously.
        Takes action without explicit permission for safe operations.
        """
        data = self.engine.data
        now = datetime.now(timezone.utc)
        executed_actions = []
        
        # Action 1: Auto-start workpieces that are due soon (within 2 days) and still PLANNED
        for wp in data.workpieces.values():
            if get_status_value(wp.status) == 'PLANNED':
                days_until_due = (wp.deadline - now).days
                if 0 <= days_until_due <= 2:
                    # AUTO-ACT: Move to IN_PROGRESS
                    wp.status = WorkpieceStatus.IN_PROGRESS
                    wp.update_timestamp()
                    
                    action = Action(
                        type="AUTO_START_WORKPIECE",
                        target_id=wp.id,
                        description=f"Autonomously started '{wp.title}' (due in {days_until_due} days)",
                        parameters={'previous_status': 'PLANNED', 'new_status': 'IN_PROGRESS'}
                    )
                    executed_actions.append(action)
        
        # Action 2: Auto-adjust priority for overdue items
        overdue = [w for w in data.workpieces.values()
                  if w.deadline < now and get_status_value(w.status) == 'IN_PROGRESS']
        
        for wp in overdue:
            if wp.priority < 9:  # Boost priority if not already max
                old_priority = wp.priority
                wp.priority = min(9, wp.priority + 2)
                wp.update_timestamp()
                
                action = Action(
                    type="AUTO_ADJUST_PRIORITY",
                    target_id=wp.id,
                    description=f"Autonomously increased priority of overdue '{wp.title}' "
                                f"from {old_priority} to {wp.priority}",
                    parameters={'old_priority': old_priority, 'new_priority': wp.priority}
                )
                executed_actions.append(action)
        
        # Action 3: Auto-organize workpieces by upcoming deadlines
        # (This is a metadata action, doesn't modify workpieces)
        active_workpieces = [w for w in data.workpieces.values()
                            if get_status_value(w.status) in ['PLANNED', 'IN_PROGRESS']]
        
        if active_workpieces:
            sorted_by_deadline = sorted(active_workpieces, key=lambda w: w.deadline)
            action = Action(
                type="AUTO_ORGANIZE",
                target_id="system",
                description=f"Autonomously organized {len(active_workpieces)} workpieces by deadline",
                parameters={'organization_type': 'deadline_sort'}
            )
            executed_actions.append(action)
        
        # Save changes if any actions were taken
        if executed_actions:
            self.engine.storage.save_data(data)
            
            self.engine._log_decision(
                DecisionType.AUTONOMOUS_ACTION,
                AutonomyLevel.ACT,
                f"Executed {len(executed_actions)} autonomous actions",
                0.9,
                executed_actions
            )
        
        return executed_actions
    
    # ========================================
    # LEVEL 4: ESCALATE - Send Critical Alerts
    # ========================================
    
    def check_escalations(self) -> List[Escalation]:
        """
        ESCALATE level: Detect critical issues and send alerts.
        Proactive intervention when metrics indicate problems.
        """
        data = self.engine.data
        now = datetime.now(timezone.utc)
        new_escalations = []
        
        # Escalation 1: Multiple overdue workpieces (CRITICAL)
        overdue = [w for w in data.workpieces.values()
                  if w.deadline < now and get_status_value(w.status) not in ['COMPLETED', 'ABANDONED']]
        
        if len(overdue) >= 3:
            escalation = Escalation(
                id=f"esc_overdue_{now.timestamp()}",
                severity='CRITICAL',
                reason='multiple_overdue',
                message=f"CRITICAL ALERT: {len(overdue)} workpieces are overdue! "
                        f"This requires immediate attention. Review and take action.",
                workpiece_ids=[w.id for w in overdue],
                created_at=now
            )
            new_escalations.append(escalation)
        
        # Escalation 2: No activity in 7 days (MEDIUM)
        all_workpieces = list(data.workpieces.values())
        if all_workpieces:
            most_recent_update = max([w.updated_at for w in all_workpieces])
            days_since_activity = (now - most_recent_update).days
            
            if days_since_activity >= 7:
                escalation = Escalation(
                    id=f"esc_inactive_{now.timestamp()}",
                    severity='MEDIUM',
                    reason='no_activity',
                    message=f"No activity detected for {days_since_activity} days. "
                            f"Are you still working on your goals? Check in with a status update.",
                    workpiece_ids=[],
                    created_at=now
                )
                new_escalations.append(escalation)
        
        # Escalation 3: Blueprint with all workpieces stalled (HIGH)
        for bp in data.blueprints.values():
            if get_status_value(bp.status) == 'ACTIVE':
                bp_workpieces = [w for w in data.workpieces.values() if w.blueprint_id == bp.id]
                if bp_workpieces:
                    stalled = [w for w in bp_workpieces 
                              if get_status_value(w.status) == 'PLANNED' 
                              and (now - w.created_at).days >= 5]
                    
                    if len(stalled) >= 3:
                        escalation = Escalation(
                            id=f"esc_stalled_{bp.id}_{now.timestamp()}",
                            severity='HIGH',
                            reason='blueprint_stalled',
                            message=f"HIGH ALERT: Blueprint '{bp.title}' has {len(stalled)} stalled workpieces. "
                                    f"Progress is blocked. Review and take action.",
                            workpiece_ids=[w.id for w in stalled],
                            created_at=now
                        )
                        new_escalations.append(escalation)
        
        # Store and log escalations
        self.escalations.extend(new_escalations)
        
        if new_escalations:
            self.engine._log_decision(
                DecisionType.ESCALATION,
                AutonomyLevel.ESCALATE,
                f"Generated {len(new_escalations)} escalations",
                1.0,
                []
            )
        
        return new_escalations
    
    # ========================================
    # LEVEL 5: REQUIRE_CONFIRMATION - Safety Gate
    # ========================================
    
    def require_confirmation_for(self, action_type: str, target: Any, details: Dict[str, Any]) -> str:
        """
        REQUIRE_CONFIRMATION level: Request explicit approval for irreversible actions.
        Final safety gate before destructive operations.
        """
        confirmation_message = f"⚠️ CONFIRMATION REQUIRED ⚠️\n\n"
        confirmation_message += f"Action: {action_type}\n"
        confirmation_message += f"Target: {target}\n"
        confirmation_message += f"Details: {details}\n\n"
        confirmation_message += f"This action is IRREVERSIBLE and requires your explicit approval.\n\n"
        confirmation_message += f"Type 'CONFIRM {action_type}' to proceed, or 'CANCEL' to abort."
        
        self.engine._log_decision(
            DecisionType.SAFETY_CHECK,
            AutonomyLevel.REQUIRE_CONFIRMATION,
            f"Requested confirmation for {action_type}",
            1.0,
            []
        )
        
        return confirmation_message
    
    # ========================================
    # Autonomous Analysis Loop
    # ========================================
    
    def run_autonomous_cycle(self) -> Dict[str, Any]:
        """
        Run complete autonomous analysis cycle through all levels.
        This should be called periodically (e.g., every hour or on demand).
        """
        results = {
            'timestamp': datetime.now(timezone.utc),
            'observations': None,
            'suggestions': [],
            'actions': [],
            'escalations': []
        }
        
        # Level 1: OBSERVE
        results['observations'] = self.observe_state()
        
        # Level 2: SUGGEST
        results['suggestions'] = self.generate_suggestions()
        
        # Level 3: ACT
        results['actions'] = self.execute_autonomous_actions()
        
        # Level 4: ESCALATE
        results['escalations'] = self.check_escalations()
        
        self.last_analysis = results['timestamp']
        
        return results
    
    def get_current_level_display(self) -> str:
        """Get human-readable display of current autonomy level."""
        return f"Current Autonomy Level: {self.engine.autonomy_level.value.upper()}"
