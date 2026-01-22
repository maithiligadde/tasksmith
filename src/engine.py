"""
TASKSMITH Core Engine

Implements the autonomous operations system with strict autonomy progression,
safety boundaries, and decision-making capabilities.
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass

from .models import (
    TasksmithData, Blueprint, Workpiece, DecisionLog, Gauge,
    BlueprintPriority, BlueprintStatus, WorkpieceStatus,
    DecisionType, AutonomyLevel, Action, GaugeMetricType, GaugeStatus
)
from .storage import Storage
from .nlp import TasksmithNLP, Intent
from . import nlp_handlers
from .autonomy import AutonomyEngine

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def get_status_value(obj):
    """Helper function to get status value from either enum or string."""
    if hasattr(obj, 'value'):
        return obj.value
    return obj


@dataclass
class AutonomyContext:
    """Context information for autonomy decision-making."""
    current_level: AutonomyLevel
    confidence_score: float
    active_workpieces: List[Workpiece]
    recent_decisions: List[DecisionLog]
    gauge_readings: List[Gauge]
    time_since_last_action: float  # hours
    operator_feedback_history: List[Dict[str, Any]]


class TasksmithEngine:
    """
    Core TASKSMITH autonomous operations engine.

    Implements the five-level autonomy progression with safety boundaries
    and override mechanisms.
    """

    def __init__(self, operator_id: str = "default", data_dir: str = "data"):
        """
        Initialize the TASKSMITH engine.

        Args:
            operator_id: Unique identifier for the operator
            data_dir: Directory for data persistence
        """
        self.operator_id = operator_id
        self.storage = Storage(data_dir, operator_id)
        self.current_autonomy_level = AutonomyLevel.OBSERVE
        self.last_action_timestamp = datetime.now(timezone.utc)

        # Initialize advanced NLP
        self.nlp = TasksmithNLP()

        # Load initial data
        self.data = self.storage.load_data()

        # Initialize autonomy engine with all 5 levels
        self.autonomy = AutonomyEngine(self)
        
        # Set autonomy level from data or default
        self.autonomy_level = AutonomyLevel.OBSERVE

        # Initialize autonomy context
        self._update_autonomy_context()

        logger.info(f"TASKSMITH Engine initialized for operator {operator_id}")

    def process_operator_input(self, input_text: str) -> str:
        """
        Process conversational input with FULL natural language understanding.
        
        NO RESTRICTIONS on understanding - guardrails enforced only at execution.

        Args:
            input_text: Natural language input from operator

        Returns:
            str: System response with any autonomous actions taken
        """
        logger.info(f"Processing operator input: {input_text[:100]}...")

        # PHASE 1: UNDERSTAND (No Restrictions)
        # Parse with advanced NLP - understands ANY input
        parsed = self.nlp.parse(input_text, context={
            'active_workpieces': len([w for w in self.data.workpieces.values() 
                                     if get_status_value(w.status) != 'COMPLETED']),
            'total_blueprints': len(self.data.blueprints),
            'autonomy_level': self.current_autonomy_level.value
        })

        logger.info(f"Parsed intent: {parsed.intent.value} (confidence: {parsed.confidence:.2f})")

        # PHASE 2: ROUTE & MAP (Intelligence)
        # Map understood intent to TASKSMITH operations
        if parsed.intent == Intent.QUENCH_COMMAND:
            return self._execute_quench(input_text)
        
        elif parsed.intent == Intent.CREATE_BLUEPRINT:
            return self._handle_nlp_blueprint_creation(parsed)
        
        elif parsed.intent == Intent.CREATE_WORKPIECE:
            return self._handle_nlp_workpiece_creation(parsed)
        
        elif parsed.intent == Intent.COMPLETE_WORKPIECE:
            return self._handle_nlp_workpiece_completion(parsed)
        
        elif parsed.intent == Intent.STATUS_REQUEST:
            return self._handle_status_request({})
        
        elif parsed.intent == Intent.SUGGESTION_REQUEST:
            return self._handle_suggestion_request()
        
        elif parsed.intent == Intent.ANALYTICS_REQUEST:
            return self._handle_analytics_request()
        
        elif parsed.intent == Intent.HELP_REQUEST:
            return self._handle_help_request()
        
        elif parsed.intent == Intent.LIST_BLUEPRINTS:
            return self._handle_list_blueprints()
        
        elif parsed.intent == Intent.LIST_WORKPIECES:
            return self._handle_list_workpieces()
        
        elif parsed.intent == Intent.DELETE_ITEM:
            return self._handle_delete_request(parsed)
        
        elif parsed.intent == Intent.UPDATE_ITEM:
            return self._handle_update_request(parsed)
        
        elif parsed.intent == Intent.GENERAL_CONVERSATION:
            return self._handle_general_conversation(input_text)
        
        else:  # UNKNOWN intent
            # Even unknown intents get intelligent handling
            return self._handle_unknown_with_suggestions(parsed)
    
    # NLP Handler Methods (delegate to nlp_handlers module)
    def _handle_nlp_blueprint_creation(self, parsed):
        """Handle blueprint creation from NLP-parsed input."""
        return nlp_handlers.handle_nlp_blueprint_creation(self, parsed)
    
    def _handle_nlp_workpiece_creation(self, parsed):
        """Handle workpiece creation from NLP-parsed input."""
        return nlp_handlers.handle_nlp_workpiece_creation(self, parsed)
    
    def _handle_nlp_workpiece_completion(self, parsed):
        """Handle workpiece completion from NLP-parsed input."""
        return nlp_handlers.handle_nlp_workpiece_completion(self, parsed)
    
    def _handle_list_blueprints(self):
        """Handle request to list blueprints."""
        return nlp_handlers.handle_list_blueprints(self)
    
    def _handle_list_workpieces(self):
        """Handle request to list workpieces."""
        return nlp_handlers.handle_list_workpieces(self)
    
    def _handle_delete_request(self, parsed):
        """Handle deletion request - requires confirmation (SAFETY)."""
        return nlp_handlers.handle_delete_request(self, parsed)
    
    def _handle_update_request(self, parsed):
        """Handle update request."""
        return nlp_handlers.handle_update_request(self, parsed)
    
    def _handle_unknown_with_suggestions(self, parsed):
        """Handle unknown intent with intelligent suggestions."""
        return nlp_handlers.handle_unknown_with_suggestions(self, parsed)

    def run_autonomous_cycle(self) -> List[str]:
        """
        Execute one cycle of autonomous operations with full autonomy level support.

        Returns:
            List[str]: Summary of actions taken
        """
        actions_taken = []

        try:
            # Update context with latest data
            self._update_autonomy_context()

            # Execute based on current autonomy level
            if self.current_autonomy_level == AutonomyLevel.OBSERVE:
                actions_taken.extend(self._observe_cycle())

            elif self.current_autonomy_level == AutonomyLevel.SUGGEST:
                actions_taken.extend(self._suggest_cycle())

            elif self.current_autonomy_level == AutonomyLevel.ACT:
                actions_taken.extend(self._act_cycle())

            elif self.current_autonomy_level == AutonomyLevel.ESCALATE:
                actions_taken.extend(self._escalate_cycle())

            elif self.current_autonomy_level == AutonomyLevel.REQUIRE_CONFIRMATION:
                actions_taken.extend(self._confirmation_cycle())

            # Evaluate autonomy progression
            self._evaluate_autonomy_progression()

            # Save state
            self.storage.save_data(self.data)

        except Exception as e:
            logger.error(f"Error in autonomous cycle: {e}")
            actions_taken.append(f"Error encountered: {e}")

        return actions_taken

    def _observe_cycle(self) -> List[str]:
        """Execute OBSERVE level operations."""
        actions = []

        # Monitor workpiece status changes
        status_changes = self._check_workpiece_status_changes()
        if status_changes:
            actions.append(f"Observed {len(status_changes)} workpiece status changes")
            self._log_decision(
                DecisionType.MONITORING,
                AutonomyLevel.OBSERVE,
                f"Status changes detected: {status_changes}",
                0.9,
                []
            )

        # Calculate gauges
        gauges_updated = self._calculate_gauges()
        if gauges_updated:
            actions.append(f"Updated {len(gauges_updated)} performance gauges")

        # Check for pattern recognition triggers
        patterns = self._detect_patterns()
        if patterns and self._calculate_confidence() > 0.7:
            self._transition_autonomy(AutonomyLevel.SUGGEST, "Pattern detected with sufficient confidence")
            actions.append("Transitioned to SUGGEST level due to pattern recognition")

        return actions

    def _suggest_cycle(self) -> List[str]:
        """Execute SUGGEST level operations - provide intelligent recommendations."""
        actions = []

        # Generate intelligent suggestions based on current state and patterns
        suggestions = self._generate_intelligent_suggestions()

        if suggestions:
            confidence = self._calculate_suggestion_confidence()
            actions.append(f"🤖 Generated {len(suggestions)} intelligent suggestions")

            # Log each suggestion with full reasoning
            for suggestion in suggestions:
                self._log_decision(
                    DecisionType.PLANNING,
                    AutonomyLevel.SUGGEST,
                    suggestion['reasoning'],
                    confidence,
                    [Action(
                        type="SUGGEST",
                        target_id=suggestion.get('target_id', ''),
                        description=suggestion['description'],
                        parameters=suggestion.get('parameters', {})
                    )]
                )

            # Queue suggestions for operator review (they will be shown in chat)
            actions.append(f"Suggestions queued for operator review (confidence: {confidence:.2f})")

            # Auto-escalate if critical issues detected
            if self._has_critical_suggestions(suggestions):
                self._transition_autonomy(AutonomyLevel.ACT, "Critical suggestions require immediate action")
                actions.append("🚨 Escalated to ACT level - critical issues detected")

        return actions

    def _act_cycle(self) -> List[str]:
        """Execute ACT level operations (reversible only)."""
        actions = []

        # Execute approved or timed-out suggestions
        reversible_actions = self._get_pending_reversible_actions()

        for action in reversible_actions:
            if self._is_action_reversible(action):
                success = self._execute_reversible_action(action)
                if success:
                    actions.append(f"Executed reversible action: {action.description}")
                    self._log_decision(
                        DecisionType.PLANNING,
                        AutonomyLevel.ACT,
                        f"Successfully executed: {action.description}",
                        0.8,
                        [action]
                    )
                else:
                    actions.append(f"Failed to execute: {action.description}")
                    self._transition_autonomy(AutonomyLevel.ESCALATE, "Action execution failed")
                    break
            else:
                # Escalate for irreversible actions
                self._transition_autonomy(AutonomyLevel.REQUIRE_CONFIRMATION, "Irreversible action required")
                actions.append("Escalated to REQUIRE_CONFIRMATION for irreversible action")
                break

        return actions

    def _escalate_cycle(self) -> List[str]:
        """Execute ESCALATE level operations."""
        actions = []

        # Generate heat checks for critical issues
        heat_checks = self._generate_heat_checks()

        if heat_checks:
            actions.append(f"Generated {len(heat_checks)} heat checks")

            for check in heat_checks:
                self._log_decision(
                    DecisionType.ESCALATION,
                    AutonomyLevel.ESCALATE,
                    check['reasoning'],
                    0.9,
                    [Action(
                        type="HEAT_CHECK",
                        target_id=check.get('target_id', ''),
                        description=check['message'],
                        parameters=check.get('parameters', {})
                    )]
                )

        # Check for unresolved escalation timeout
        if self._escalation_timed_out():
            self._transition_autonomy(AutonomyLevel.REQUIRE_CONFIRMATION, "Escalation timeout exceeded")
            actions.append("Escalated to REQUIRE_CONFIRMATION due to unresolved issues")

        return actions

    def _confirmation_cycle(self) -> List[str]:
        """Execute REQUIRE_CONFIRMATION level operations."""
        actions = []

        # Check for pending confirmations
        pending_confirmations = self._get_pending_confirmations()

        if not pending_confirmations:
            # No pending confirmations, can de-escalate
            self._transition_autonomy(AutonomyLevel.OBSERVE, "No pending confirmations")
            actions.append("Returned to OBSERVE level - no pending confirmations")
        else:
            # Send confirmation requests
            for confirmation in pending_confirmations:
                actions.append(f"Pending confirmation required: {confirmation['description']}")

                self._log_decision(
                    DecisionType.ESCALATION,
                    AutonomyLevel.REQUIRE_CONFIRMATION,
                    confirmation['reasoning'],
                    0.95,
                    []
                )

        return actions

    def _transition_autonomy(self, new_level: AutonomyLevel, reason: str) -> None:
        """Transition between autonomy levels."""
        old_level = self.current_autonomy_level
        self.current_autonomy_level = new_level

        logger.info(f"Autonomy transition: {old_level} -> {new_level} (Reason: {reason})")

        self._log_decision(
            DecisionType.PLANNING,
            new_level,
            f"Autonomy level transition: {old_level} -> {new_level}. Reason: {reason}",
            1.0,
            [Action(
                type="AUTONOMY_TRANSITION",
                target_id="",
                description=f"Changed autonomy level from {old_level} to {new_level}",
                parameters={"reason": reason, "old_level": old_level.value, "new_level": new_level.value}
            )]
        )

    def _update_autonomy_context(self) -> None:
        """Update the current autonomy context."""
        # This would be implemented with actual context gathering logic
        pass

    def _is_blueprint_creation(self, input_lower: str) -> bool:
        """Check if input is requesting blueprint creation."""
        blueprint_keywords = ['create blueprint', 'new blueprint', 'add blueprint', 'blueprint for']
        return any(keyword in input_lower for keyword in blueprint_keywords)

    def _is_workpiece_creation(self, input_lower: str) -> bool:
        """Check if input is requesting workpiece creation."""
        workpiece_keywords = ['create workpiece', 'new task', 'add task', 'workpiece for']
        return any(keyword in input_lower for keyword in workpiece_keywords)

    def _is_status_request(self, input_lower: str) -> bool:
        """Check if input is requesting status information."""
        status_keywords = ['status', 'progress', 'how am i doing', 'what\'s happening', 'show me']
        return any(keyword in input_lower for keyword in status_keywords)

    def _is_completion_request(self, input_lower: str) -> bool:
        """Check if input is requesting task completion."""
        completion_keywords = ['complete', 'finish', 'done', 'mark as complete']
        return any(keyword in input_lower for keyword in completion_keywords)

    def _is_help_request(self, input_lower: str) -> bool:
        """Check if input is requesting help."""
        help_keywords = ['help', 'what can you do', 'commands', 'guide']
        return any(keyword in input_lower for keyword in help_keywords)

    def _is_suggestion_request(self, input_lower: str) -> bool:
        """Check if input is requesting suggestions."""
        suggestion_keywords = ['suggest', 'recommend', 'what should i', 'next']
        return any(keyword in input_lower for keyword in suggestion_keywords)

    def _is_analytics_request(self, input_lower: str) -> bool:
        """Check if input is requesting analytics."""
        analytics_keywords = ['analytics', 'metrics', 'performance', 'gauges']
        return any(keyword in input_lower for keyword in analytics_keywords)

    def _is_quench_command(self, input_text: str) -> bool:
        """Check if input contains a quench command."""
        quench_keywords = ['quench', 'override', 'stop all', 'cancel all', 'emergency stop']
        return any(keyword in input_text.lower() for keyword in quench_keywords)

    def _execute_quench(self, input_text: str) -> str:
        """Execute a quench command."""
        self._transition_autonomy(AutonomyLevel.OBSERVE, f"Operator quench command: {input_text}")

        # Reset any pending autonomous actions
        self._cancel_pending_actions()

        self.storage.save_data(self.data)

        return "TASKSMITH autonomy quenched. Returned to OBSERVE level. All pending autonomous actions cancelled."

    def _log_decision(self, decision_type: DecisionType, autonomy_level: AutonomyLevel,
                     reasoning: str, confidence: float, actions: List[Action]) -> None:
        """Log a decision to the decision log."""
        decision = DecisionLog(
            operator_id=self.operator_id,
            decision_type=decision_type,
            autonomy_level=autonomy_level,
            reasoning=reasoning,
            confidence_score=confidence,
            actions_taken=actions,
            reversible=all(action.type in ['SUGGEST', 'REPRIORITIZE', 'EXTEND_DEADLINE'] for action in actions),
            quenched=False
        )

        self.data.decision_logs[decision.id] = decision

    def _check_workpiece_status_changes(self) -> List[Dict[str, Any]]:
        """Check for workpiece status changes since last cycle."""
        changes = []
        current_time = datetime.now(timezone.utc)

        for workpiece in self.data.workpieces.values():
            wp_status = get_status_value(workpiece.status)
            
            # Check for overdue workpieces
            if (wp_status in ['PLANNED', 'IN_PROGRESS'] and
                workpiece.deadline < current_time):
                changes.append({
                    'workpiece_id': workpiece.id,
                    'change_type': 'overdue',
                    'old_status': wp_status,
                    'new_status': 'overdue',
                    'deadline': workpiece.deadline.isoformat()
                })

            # Check for long-stagnant workpieces (7+ days no progress)
            last_update = max(workpiece.created_at, workpiece.updated_at)
            days_stagnant = (current_time - last_update).days
            if days_stagnant >= 7 and wp_status == 'IN_PROGRESS':
                changes.append({
                    'workpiece_id': workpiece.id,
                    'change_type': 'stagnant',
                    'days_stagnant': days_stagnant,
                    'status': wp_status
                })

        return changes

    def _calculate_gauges(self) -> List[Gauge]:
        """Calculate performance gauges for the current period."""
        gauges = []
        current_time = datetime.now(timezone.utc)

        # Calculate velocity (workpieces completed per week)
        completed_this_week = [
            w for w in self.data.workpieces.values()
            if w.completed_at and (current_time - w.completed_at).days <= 7
        ]
        velocity = len(completed_this_week)

        # Calculate consistency (completion rate vs planned)
        total_planned = len([w for w in self.data.workpieces.values()
                           if get_status_value(w.status) in ['PLANNED', 'IN_PROGRESS']])
        consistency = velocity / max(total_planned, 1)  # Avoid division by zero

        # Calculate procrastination score (overdue workpieces ratio)
        overdue_count = len([w for w in self.data.workpieces.values()
                           if w.deadline < current_time and get_status_value(w.status) != 'COMPLETED'])
        total_active = len([w for w in self.data.workpieces.values()
                          if get_status_value(w.status) != 'COMPLETED'])
        procrastination = overdue_count / max(total_active, 1)

        # Calculate overload indicator (high workload density)
        active_workpieces = [w for w in self.data.workpieces.values()
                           if get_status_value(w.status) == 'IN_PROGRESS']
        total_effort = sum(w.estimated_effort for w in active_workpieces)
        overload = total_effort / 40.0  # Assuming 40 hours/week capacity

        # Create gauge records
        gauges.extend([
            Gauge(
                operator_id=self.operator_id,
                metric_type=GaugeMetricType.VELOCITY,
                period="WEEKLY",
                date=current_time.date(),
                value=float(velocity),
                baseline=2.0,  # Historical baseline
                threshold=1.0,  # Minimum acceptable
                status=GaugeStatus.NORMAL if velocity >= 1.0 else GaugeStatus.WARNING
            ),
            Gauge(
                operator_id=self.operator_id,
                metric_type=GaugeMetricType.CONSISTENCY,
                period="WEEKLY",
                date=current_time.date(),
                value=consistency,
                baseline=0.7,
                threshold=0.5,
                status=GaugeStatus.NORMAL if consistency >= 0.5 else GaugeStatus.WARNING
            ),
            Gauge(
                operator_id=self.operator_id,
                metric_type=GaugeMetricType.PROCRASTINATION,
                period="WEEKLY",
                date=current_time.date(),
                value=procrastination,
                baseline=0.2,
                threshold=0.6,
                status=GaugeStatus.NORMAL if procrastination <= 0.6 else GaugeStatus.CRITICAL
            ),
            Gauge(
                operator_id=self.operator_id,
                metric_type=GaugeMetricType.OVERLOAD,
                period="WEEKLY",
                date=current_time.date(),
                value=overload,
                baseline=1.0,
                threshold=1.25,
                status=GaugeStatus.NORMAL if overload <= 1.25 else GaugeStatus.WARNING
            )
        ])

        # Store gauges in data
        for gauge in gauges:
            self.data.gauges[gauge.id] = gauge

        return gauges

    def _detect_patterns(self) -> List[Dict[str, Any]]:
        """Detect patterns in execution data."""
        patterns = []
        current_time = datetime.now(timezone.utc)

        # Pattern 1: Procrastination pattern (consistently missing deadlines)
        recent_gauges = [g for g in self.data.gauges.values()
                        if (current_time - g.calculated_at).days <= 30]
        procrastination_gauges = [g for g in recent_gauges
                                if g.metric_type == GaugeMetricType.PROCRASTINATION]

        if len(procrastination_gauges) >= 3:
            avg_procrastination = sum(g.value for g in procrastination_gauges) / len(procrastination_gauges)
            if avg_procrastination > 0.5:
                patterns.append({
                    'type': 'procrastination',
                    'severity': 'high' if avg_procrastination > 0.7 else 'medium',
                    'confidence': min(avg_procrastination * 2, 0.9),
                    'description': f"Consistent procrastination pattern detected (avg: {avg_procrastination:.2f})",
                    'recommendation': 'Consider breaking workpieces into smaller, time-bound chunks'
                })

        # Pattern 2: Overload pattern (consistently over capacity)
        overload_gauges = [g for g in recent_gauges
                          if g.metric_type == GaugeMetricType.OVERLOAD]

        if len(overload_gauges) >= 3:
            avg_overload = sum(g.value for g in overload_gauges) / len(overload_gauges)
            if avg_overload > 1.2:
                patterns.append({
                    'type': 'overload',
                    'severity': 'high' if avg_overload > 1.5 else 'medium',
                    'confidence': min((avg_overload - 1.0) * 2, 0.9),
                    'description': f"Consistent overload pattern detected (avg: {avg_overload:.2f})",
                    'recommendation': 'Consider reducing concurrent workpieces or extending deadlines'
                })

        # Pattern 3: Success pattern (high velocity with good consistency)
        velocity_gauges = [g for g in recent_gauges
                          if g.metric_type == GaugeMetricType.VELOCITY]
        consistency_gauges = [g for g in recent_gauges
                             if g.metric_type == GaugeMetricType.CONSISTENCY]

        if velocity_gauges and consistency_gauges:
            avg_velocity = sum(g.value for g in velocity_gauges) / len(velocity_gauges)
            avg_consistency = sum(g.value for g in consistency_gauges) / len(consistency_gauges)

            if avg_velocity >= 3.0 and avg_consistency >= 0.8:
                patterns.append({
                    'type': 'success',
                    'severity': 'high',
                    'confidence': 0.8,
                    'description': f"High-performance pattern detected (velocity: {avg_velocity:.1f}, consistency: {avg_consistency:.2f})",
                    'recommendation': 'Current approach is working well - consider scaling up ambitious workpieces'
                })

        return patterns

    def _calculate_confidence(self) -> float:
        """Calculate overall confidence score for autonomous decisions."""
        if not self.data.decision_logs:
            return 0.5  # Default confidence

        # Analyze recent decision outcomes
        recent_decisions = [
            d for d in self.data.decision_logs.values()
            if (datetime.now(timezone.utc) - d.timestamp).days <= 30
        ]

        if not recent_decisions:
            return 0.5

        # Calculate success rate (decisions that led to positive outcomes)
        successful_decisions = sum(1 for d in recent_decisions if not d.quenched)
        success_rate = successful_decisions / len(recent_decisions)

        # Factor in autonomy level (higher levels require more confidence)
        level_multiplier = {
            AutonomyLevel.OBSERVE: 1.0,
            AutonomyLevel.SUGGEST: 0.9,
            AutonomyLevel.ACT: 0.8,
            AutonomyLevel.ESCALATE: 0.7,
            AutonomyLevel.REQUIRE_CONFIRMATION: 0.6
        }.get(self.current_autonomy_level, 1.0)

        # Calculate final confidence
        confidence = success_rate * level_multiplier

        # Bound between 0.1 and 0.95
        return max(0.1, min(0.95, confidence))

    def _generate_suggestions(self) -> List[Dict[str, Any]]:
        """Generate intelligent suggestions based on current state."""
        suggestions = []
        patterns = self._detect_patterns()

        # Generate suggestions based on detected patterns
        for pattern in patterns:
            if pattern['type'] == 'procrastination':
                suggestions.append({
                    'description': 'Break large workpieces into smaller, 2-hour chunks with specific deadlines',
                    'reasoning': pattern['description'],
                    'target_type': 'workpiece_management',
                    'confidence': pattern['confidence'],
                    'parameters': {'strategy': 'timeboxing'}
                })

            elif pattern['type'] == 'overload':
                suggestions.append({
                    'description': 'Temporarily pause lowest-priority workpieces to reduce cognitive load',
                    'reasoning': pattern['description'],
                    'target_type': 'workload_adjustment',
                    'confidence': pattern['confidence'],
                    'parameters': {'reduction_percentage': 20}
                })

            elif pattern['type'] == 'success':
                suggestions.append({
                    'description': 'Increase ambition level for new workpieces - current velocity supports it',
                    'reasoning': pattern['description'],
                    'target_type': 'planning_adjustment',
                    'confidence': pattern['confidence'],
                    'parameters': {'ambition_multiplier': 1.3}
                })

        # Check for overdue workpieces needing attention
        current_time = datetime.now(timezone.utc)
        overdue_workpieces = [
            w for w in self.data.workpieces.values()
            if w.deadline < current_time and get_status_value(w.status) != 'COMPLETED'
        ]

        if overdue_workpieces:
            suggestions.append({
                'description': f'Address {len(overdue_workpieces)} overdue workpieces requiring immediate attention',
                'reasoning': f'{len(overdue_workpieces)} workpieces past deadline',
                'target_type': 'escalation',
                'confidence': 0.8,
                'parameters': {'workpiece_ids': [w.id for w in overdue_workpieces]}
            })

        return suggestions

    def _should_escalate_suggestion(self) -> bool:
        """Determine if suggestions should be escalated to actions."""
        # Escalate if suggestions have been pending too long
        pending_suggestions = [
            d for d in self.data.decision_logs.values()
            if d.decision_type == DecisionType.PLANNING and
            d.autonomy_level == AutonomyLevel.SUGGEST and
            (datetime.now(timezone.utc) - d.timestamp).hours > 24
        ]

        # Escalate if critical patterns detected
        patterns = self._detect_patterns()
        critical_patterns = [p for p in patterns if p.get('severity') == 'high']

        return len(pending_suggestions) > 0 or len(critical_patterns) > 0

    def _get_pending_reversible_actions(self) -> List[Action]:
        """Get pending reversible actions ready for execution."""
        # Look for recent decisions that can be acted upon
        recent_decisions = [
            d for d in self.data.decision_logs.values()
            if d.autonomy_level in [AutonomyLevel.SUGGEST, AutonomyLevel.ACT] and
            not d.quenched and
            (datetime.now(timezone.utc) - d.timestamp).hours <= 12
        ]

        actions = []
        for decision in recent_decisions:
            for action in decision.actions_taken:
                if self._is_action_reversible(action):
                    actions.append(action)

        return actions

    def _is_action_reversible(self, action: Action) -> bool:
        """Check if an action is reversible."""
        reversible_actions = [
            'SUGGEST', 'REPRIORITIZE', 'EXTEND_DEADLINE',
            'ADJUST_WORKLOAD', 'UPDATE_PRIORITY'
        ]
        return action.type in reversible_actions

    def _execute_reversible_action(self, action: Action) -> bool:
        """Execute a reversible action."""
        try:
            if action.type == 'REPRIORITIZE':
                return self._execute_reprioritize(action)
            elif action.type == 'EXTEND_DEADLINE':
                return self._execute_extend_deadline(action)
            elif action.type == 'ADJUST_WORKLOAD':
                return self._execute_adjust_workload(action)
            else:
                logger.warning(f"Unknown reversible action type: {action.type}")
                return False
        except Exception as e:
            logger.error(f"Failed to execute reversible action {action.type}: {e}")
            return False

    def _execute_reprioritize(self, action: Action) -> bool:
        """Execute workpiece reprioritization."""
        workpiece_id = action.target_id
        if workpiece_id not in self.data.workpieces:
            return False

        workpiece = self.data.workpieces[workpiece_id]
        # Simple reprioritization logic - could be more sophisticated
        current_priority = workpiece.priority
        workpiece.priority = min(10, current_priority + 1)  # Increase priority
        workpiece.update_timestamp()

        logger.info(f"Reprioritized workpiece {workpiece_id} from {current_priority} to {workpiece.priority}")
        return True

    def _execute_extend_deadline(self, action: Action) -> bool:
        """Execute deadline extension."""
        workpiece_id = action.target_id
        if workpiece_id not in self.data.workpieces:
            return False

        workpiece = self.data.workpieces[workpiece_id]
        # Extend by 20% of remaining time, max 7 days
        remaining_hours = (workpiece.deadline - datetime.now(timezone.utc)).total_seconds() / 3600
        extension_hours = min(remaining_hours * 0.2, 7 * 24)  # 20% or 7 days, whichever smaller

        from datetime import timedelta
        workpiece.deadline += timedelta(hours=extension_hours)
        workpiece.update_timestamp()

        logger.info(f"Extended deadline for workpiece {workpiece_id} by {extension_hours:.1f} hours")
        return True

    def _execute_adjust_workload(self, action: Action) -> bool:
        """Execute workload adjustment."""
        # This would involve adjusting multiple workpieces
        # For now, just mark as successful
        logger.info(f"Executed workload adjustment: {action.description}")
        return True

    def _generate_heat_checks(self) -> List[Dict[str, Any]]:
        """Generate heat checks for critical issues."""
        heat_checks = []
        current_time = datetime.now(timezone.utc)

        # Check for severely overdue workpieces
        severely_overdue = [
            w for w in self.data.workpieces.values()
            if w.deadline < current_time and get_status_value(w.status) != 'COMPLETED' and
            (current_time - w.deadline).days >= 7
        ]

        if severely_overdue:
            heat_checks.append({
                'message': f"HEAT CHECK: {len(severely_overdue)} workpieces severely overdue (7+ days). Immediate attention required.",
                'reasoning': f"Critical delay in {len(severely_overdue)} workpieces",
                'target_id': severely_overdue[0].id,  # Focus on first one
                'parameters': {'workpiece_ids': [w.id for w in severely_overdue]}
            })

        # Check for stagnant workpieces
        stagnant = [
            w for w in self.data.workpieces.values()
            if get_status_value(w.status) == 'IN_PROGRESS' and
            (current_time - w.updated_at).days >= 14
        ]

        if stagnant:
            heat_checks.append({
                'message': f"HEAT CHECK: {len(stagnant)} workpieces stagnant for 2+ weeks. Are these still relevant?",
                'reasoning': f"Long-term stagnation in {len(stagnant)} workpieces",
                'target_id': stagnant[0].id,
                'parameters': {'workpiece_ids': [w.id for w in stagnant]}
            })

        return heat_checks

    def _escalation_timed_out(self) -> bool:
        """Check if current escalation has timed out."""
        # Look for recent escalations that haven't been resolved
        recent_escalations = [
            d for d in self.data.decision_logs.values()
            if d.decision_type == DecisionType.ESCALATION and
            (datetime.now(timezone.utc) - d.timestamp).hours > 48
        ]
        return len(recent_escalations) > 0

    def _get_pending_confirmations(self) -> List[Dict[str, Any]]:
        """Get pending confirmations requiring operator approval."""
        # Look for REQUIRE_CONFIRMATION level decisions that haven't been resolved
        pending = [
            {
                'description': f"Pending confirmation: {d.reasoning}",
                'reasoning': d.reasoning,
                'decision_id': d.id,
                'timestamp': d.timestamp.isoformat()
            }
            for d in self.data.decision_logs.values()
            if d.autonomy_level == AutonomyLevel.REQUIRE_CONFIRMATION and
            not d.quenched and
            (datetime.now(timezone.utc) - d.timestamp).hours <= 72  # Expire after 3 days
        ]
        return pending

    def _evaluate_autonomy_progression(self) -> None:
        """Evaluate and potentially progress autonomy level."""
        current_confidence = self._calculate_confidence()

        # Simple progression logic based on confidence and recent performance
        if (self.current_autonomy_level == AutonomyLevel.OBSERVE and
            current_confidence > 0.7 and len(self.data.decision_logs) >= 5):
            self._transition_autonomy(AutonomyLevel.SUGGEST, "Confidence threshold met for suggestions")

        elif (self.current_autonomy_level == AutonomyLevel.SUGGEST and
              current_confidence > 0.8 and
              sum(1 for d in self.data.decision_logs.values() if not d.quenched) >= 10):
            self._transition_autonomy(AutonomyLevel.ACT, "Consistent positive outcomes enable autonomous actions")

    def _handle_blueprint_creation(self, intent: Dict[str, Any]) -> str:
        """Handle blueprint creation requests."""
        text = intent.get('text', '').lower()

        # Extract potential blueprint title and description
        title = "New Blueprint"
        description = None

        # Simple parsing - could be enhanced with NLP
        if 'for' in text:
            parts = text.split('for', 1)
            if len(parts) > 1:
                title = parts[1].strip().capitalize()

        # Create blueprint
        blueprint = Blueprint(
            operator_id=self.operator_id,
            title=title,
            description=description,
            priority=BlueprintPriority.MEDIUM
        )

        self.data.blueprints[blueprint.id] = blueprint
        self.storage.save_data(self.data)

        self._log_decision(
            DecisionType.PLANNING,
            AutonomyLevel.OBSERVE,
            f"Created blueprint: {title}",
            1.0,
            [Action(
                type="CREATE_BLUEPRINT",
                target_id=blueprint.id,
                description=f"Created blueprint '{title}'",
                parameters={'title': title, 'description': description}
            )]
        )

        return f"Blueprint '{title}' created successfully. Use it to generate executable workpieces."

    def _handle_status_request(self, intent: Dict[str, Any]) -> str:
        """Handle status information requests."""
        active_workpieces = [
            w for w in self.data.workpieces.values()
            if get_status_value(w.status) != 'COMPLETED'
        ]

        completed_count = len([
            w for w in self.data.workpieces.values()
            if get_status_value(w.status) == 'COMPLETED'
        ])

        overdue_count = len([
            w for w in self.data.workpieces.values()
            if w.deadline < datetime.now(timezone.utc) and get_status_value(w.status) != 'COMPLETED'
        ])

        response = f"STATUS REPORT:\n"
        response += f"- Active workpieces: {len(active_workpieces)}\n"
        response += f"- Completed workpieces: {completed_count}\n"
        response += f"- Overdue workpieces: {overdue_count}\n"
        response += f"- Autonomy level: {self.current_autonomy_level.value}\n"

        if active_workpieces:
            response += "\nActive workpieces:\n"
            for w in active_workpieces[:5]:  # Show first 5
                days_left = (w.deadline - datetime.now(timezone.utc)).days
                status_icon = "[!]" if days_left < 0 else "[~]" if days_left < 3 else "[OK]"
                response += f"  {status_icon} {w.title} (due in {days_left} days)\n"

        return response

    def _handle_confirmation(self, intent: Dict[str, Any]) -> str:
        """Handle confirmation responses."""
        text = intent.get('text', '').lower()

        # Look for recent REQUIRE_CONFIRMATION decisions
        pending_confirmations = self._get_pending_confirmations()

        if not pending_confirmations:
            return "No pending confirmations found."

        # For now, approve the most recent one
        latest_confirmation = max(pending_confirmations, key=lambda x: x['timestamp'])

        if 'yes' in text or 'confirm' in text or 'approve' in text:
            # Mark as approved and transition to ACT level
            self._transition_autonomy(AutonomyLevel.ACT, f"Operator approved: {latest_confirmation['description']}")
            return f"Approved: {latest_confirmation['description']}"
        else:
            # Deny and return to OBSERVE
            self._transition_autonomy(AutonomyLevel.OBSERVE, f"Operator denied: {latest_confirmation['description']}")
            return f"Denied: {latest_confirmation['description']}"

    def _handle_general_query(self, intent: Dict[str, Any]) -> str:
        """Handle general queries and conversation."""
        text = intent.get('text', '').lower()

        if 'help' in text:
            return """
TASKSMITH Commands:
- 'create blueprint for [topic]' - Create a new goal
- 'status' - View current progress
- 'quench' - Stop all autonomous actions
- 'yes/confirm' - Approve pending actions
- 'exit' - Quit

Autonomy levels: OBSERVE → SUGGEST → ACT → ESCALATE → REQUIRE CONFIRMATION
Current level: {self.current_autonomy_level.value}
            """
        else:
            return "I'm here to help manage your workpieces and goals. Try 'help' for available commands or 'create blueprint for [topic]' to get started."

    def _cancel_pending_actions(self) -> None:
        """Cancel all pending autonomous actions."""
        # Mark recent decisions as quenched
        recent_decisions = [
            d for d in self.data.decision_logs.values()
            if (datetime.now(timezone.utc) - d.timestamp).hours <= 24
        ]

        for decision in recent_decisions:
            decision.quenched = True
            decision.update_timestamp()

        logger.info("Cancelled all pending autonomous actions")

    def _calculate_suggestion_confidence(self) -> float:
        """Calculate confidence for suggestions."""
        if not self.data.decision_logs:
            return 0.6  # Default confidence for new users

        # Analyze recent suggestion outcomes
        recent_suggestions = [
            d for d in self.data.decision_logs.values()
            if d.decision_type == DecisionType.PLANNING and
            d.autonomy_level == AutonomyLevel.SUGGEST and
            (datetime.now(timezone.utc) - d.timestamp).days <= 7
        ]

        if not recent_suggestions:
            return 0.7

        # Calculate acceptance rate
        accepted_suggestions = sum(1 for d in recent_suggestions if not d.quenched)
        acceptance_rate = accepted_suggestions / len(recent_suggestions)

        return max(0.5, min(0.95, acceptance_rate))

    def _has_critical_suggestions(self, suggestions: List[Dict[str, Any]]) -> bool:
        """Check if suggestions contain critical issues."""
        return any(s.get('target_type') == 'escalation' for s in suggestions)

    def _generate_intelligent_suggestions(self) -> List[Dict[str, Any]]:
        """Generate intelligent suggestions based on current state and patterns."""
        suggestions = []

        # Get current performance data
        current_time = datetime.now(timezone.utc)
        active_workpieces = [
            w for w in self.data.workpieces.values()
            if get_status_value(w.status) in ['PLANNED', 'IN_PROGRESS']
        ]

        # Suggestion 1: Check for overdue workpieces
        overdue_workpieces = [
            w for w in active_workpieces
            if w.deadline < current_time
        ]

        if overdue_workpieces:
            suggestions.append({
                'description': f'Focus on {len(overdue_workpieces)} overdue workpieces requiring immediate attention',
                'reasoning': f'{len(overdue_workpieces)} workpieces are past their deadlines',
                'target_type': 'escalation',
                'confidence': 0.9,
                'parameters': {'workpiece_ids': [w.id for w in overdue_workpieces], 'priority': 'urgent'}
            })

        # Suggestion 2: Check for workload balance
        if len(active_workpieces) > 5:
            suggestions.append({
                'description': 'Consider reducing concurrent workpieces to improve focus and completion rates',
                'reasoning': f'Currently managing {len(active_workpieces)} active workpieces - high cognitive load detected',
                'target_type': 'workload_management',
                'confidence': 0.75,
                'parameters': {'current_load': len(active_workpieces), 'recommended_max': 3}
            })

        # Suggestion 3: Check for completion patterns
        completed_recently = [
            w for w in self.data.workpieces.values()
            if w.completed_at and (current_time - w.completed_at).days <= 7
        ]

        if completed_recently and len(active_workpieces) == 0:
            suggestions.append({
                'description': 'Great progress! Consider creating new workpieces to maintain momentum',
                'reasoning': f'Completed {len(completed_recently)} workpieces recently with no active items',
                'target_type': 'planning',
                'confidence': 0.8,
                'parameters': {'recent_completions': len(completed_recently)}
            })

        # Suggestion 4: Blueprint utilization
        if self.data.blueprints and not active_workpieces:
            blueprint_names = [b.title for b in self.data.blueprints.values()]
            suggestions.append({
                'description': f'Convert blueprints to actionable workpieces: {", ".join(blueprint_names[:2])}',
                'reasoning': f'Have {len(self.data.blueprints)} blueprints but no active workpieces',
                'target_type': 'planning',
                'confidence': 0.85,
                'parameters': {'available_blueprints': len(self.data.blueprints)}
            })

        return suggestions

    def _handle_blueprint_creation_from_text(self, input_text: str) -> str:
        """Handle blueprint creation from natural language input."""
        # Extract title from various patterns
        title = self._extract_title_from_text(input_text, [
            'create blueprint for', 'new blueprint for', 'add blueprint for',
            'blueprint for', 'create a blueprint for', 'make a blueprint for'
        ])

        if not title:
            return "I couldn't understand what blueprint you'd like to create. Try: 'create blueprint for learning Python'"

        # Create blueprint
        blueprint = Blueprint(
            operator_id=self.operator_id,
            title=title,
            description=None,  # Could extract from text
            priority=BlueprintPriority.MEDIUM
        )

        self.data.blueprints[blueprint.id] = blueprint
        self.storage.save_data(self.data)

        self._log_decision(
            DecisionType.PLANNING,
            AutonomyLevel.OBSERVE,
            f"Created blueprint: {title}",
            1.0,
            [Action(
                type="CREATE_BLUEPRINT",
                target_id=blueprint.id,
                description=f"Created blueprint '{title}'",
                parameters={'title': title}
            )]
        )

        return f"Blueprint '{title}' created successfully. You can now create workpieces for this goal."

    def _handle_workpiece_creation_from_text(self, input_text: str) -> str:
        """Handle workpiece creation from natural language input."""
        # Check if we have any blueprints first
        if not self.data.blueprints:
            return "You need to create a blueprint first before adding workpieces. Try: 'create blueprint for [goal]'"

        # Extract workpiece details
        title = self._extract_title_from_text(input_text, [
            'create workpiece for', 'new task for', 'add task for',
            'workpiece for', 'create a task for'
        ])

        if not title:
            return "I couldn't understand what workpiece you'd like to create. Try: 'create workpiece for writing documentation'"

        # Find the most recent blueprint or ask user
        blueprint_id = None
        if len(self.data.blueprints) == 1:
            blueprint_id = list(self.data.blueprints.keys())[0]
        else:
            # For now, use the first blueprint - could be enhanced to ask user
            blueprint_id = list(self.data.blueprints.keys())[0]

        # Extract deadline hints from text
        deadline = self._extract_deadline_from_text(input_text)
        if not deadline:
            deadline = datetime.now(timezone.utc) + timedelta(days=7)  # Default 1 week

        # Extract effort estimate
        effort = self._extract_effort_from_text(input_text)
        if not effort:
            effort = 4.0  # Default 4 hours

        # Create workpiece
        workpiece = Workpiece(
            blueprint_id=blueprint_id,
            title=title,
            deadline=deadline,
            estimated_effort=effort,
            status=WorkpieceStatus.PLANNED
        )

        self.data.workpieces[workpiece.id] = workpiece
        self.storage.save_data(self.data)

        self._log_decision(
            DecisionType.PLANNING,
            AutonomyLevel.OBSERVE,
            f"Created workpiece: {title}",
            0.9,
            [Action(
                type="CREATE_WORKPIECE",
                target_id=workpiece.id,
                description=f"Created workpiece '{title}'",
                parameters={'title': title, 'effort': effort}
            )]
        )

        return f"Workpiece '{title}' created successfully. Estimated effort: {effort} hours, due: {deadline.strftime('%Y-%m-%d')}."

    def _handle_workpiece_completion(self, input_lower: str) -> str:
        """Handle workpiece completion requests."""
        # Find workpieces that match the description
        matching_workpieces = []

        for wp in self.data.workpieces.values():
            if wp.status != WorkpieceStatus.COMPLETED:
                # Check if any words from the workpiece title appear in the input
                wp_words = wp.title.lower().split()
                input_words = input_lower.split()

                # Simple matching - could be enhanced
                if any(word in input_words for word in wp_words):
                    matching_workpieces.append(wp)

        if not matching_workpieces:
            return "I couldn't find a matching active workpiece. Check your current status to see available workpieces."

        if len(matching_workpieces) > 1:
            return f"I found {len(matching_workpieces)} matching workpieces. Please be more specific or use the exact title."

        # Complete the workpiece
        workpiece = matching_workpieces[0]
        workpiece.status = WorkpieceStatus.COMPLETED
        workpiece.completed_at = datetime.now(timezone.utc)
        workpiece.actual_effort = workpiece.estimated_effort  # Simplified
        workpiece.update_timestamp()

        self.storage.save_data(self.data)

        self._log_decision(
            DecisionType.PLANNING,
            AutonomyLevel.OBSERVE,
            f"Completed workpiece: {workpiece.title}",
            1.0,
            [Action(
                type="COMPLETE_WORKPIECE",
                target_id=workpiece.id,
                description=f"Completed workpiece '{workpiece.title}'",
                parameters={'actual_effort': workpiece.actual_effort}
            )]
        )

        return f"✅ Workpiece '{workpiece.title}' marked as completed! Great progress!"

    def _handle_help_request(self) -> str:
        """Handle help requests."""
        return """
🤖 TASKSMITH Commands - I'm here to help you manage your goals and tasks:

🎯 BLUEPRINTS (High-level goals):
• "create blueprint for learning Python"
• "create blueprint for building a mobile app"

⚙️ WORKPIECES (Specific tasks):
• "create workpiece for writing documentation"
• "complete writing documentation"
• "mark documentation as done"

📊 STATUS & MONITORING:
• "status" - See your current progress
• "what's happening" - Overview of active work
• "how am I doing" - Performance summary

🛡️ SAFETY & CONTROL:
• "quench" - Emergency stop all autonomy
• "override" - Same as quench

💡 SUGGESTIONS & HELP:
• "what should I work on next"
• "suggest something"
• "help" - Show this guide

🔄 AUTONOMY LEVELS:
• OBSERVE - Monitoring and learning
• SUGGEST - Providing recommendations
• ACT - Executing reversible actions
• ESCALATE - Sending urgent notifications
• REQUIRE CONFIRMATION - Asking for approval

Current autonomy level: {self.current_autonomy_level.value}

Try starting with: "create blueprint for [your goal]"
        """.format(self=self)

    def _handle_suggestion_request(self) -> str:
        """Handle requests for suggestions."""
        if not self.data.workpieces:
            return "You don't have any active workpieces yet. Try creating some workpieces first, or create a blueprint to get started."

        # Find highest priority incomplete workpiece
        active_workpieces = [
            wp for wp in self.data.workpieces.values()
            if get_status_value(wp.status) in ['PLANNED', 'IN_PROGRESS']
        ]

        if not active_workpieces:
            return "All your workpieces are completed! Great job. Consider creating new workpieces or blueprints for your next goals."

        # Sort by priority (highest first) and deadline (soonest first)
        sorted_workpieces = sorted(
            active_workpieces,
            key=lambda wp: (-wp.priority, wp.deadline)
        )

        recommended = sorted_workpieces[0]

        days_left = (recommended.deadline - datetime.now(timezone.utc)).days
        status_info = "not started" if get_status_value(recommended.status) == 'PLANNED' else "in progress"

        return f"""
🎯 RECOMMENDED: '{recommended.title}'

📋 Details:
• Status: {status_info}
• Priority: {recommended.priority}/10
• Effort: {recommended.estimated_effort} hours
• Deadline: {recommended.deadline.strftime('%Y-%m-%d')} ({days_left} days left)

💡 Why this one?
• Highest priority among your active workpieces
• Soonest deadline requiring attention
• Good balance of effort vs. time available

Start working on this workpiece? (Reply 'yes' to begin, or 'no' for other suggestions)
        """

    def _handle_analytics_request(self) -> str:
        """Handle analytics and performance requests."""
        if not self.data.gauges:
            return "No performance data available yet. Complete some workpieces to see analytics."

        # Get latest gauges
        latest_gauges = {}
        for gauge in self.data.gauges.values():
            key = gauge.metric_type.value
            if key not in latest_gauges or gauge.calculated_at > latest_gauges[key]['calculated_at']:
                latest_gauges[key] = {
                    'value': gauge.value,
                    'status': gauge.status.value,
                    'baseline': gauge.baseline
                }

        response = "📊 PERFORMANCE ANALYTICS:\n\n"

        # Velocity
        if 'VELOCITY' in latest_gauges:
            v = latest_gauges['VELOCITY']
            response += f"⚡ Velocity: {v['value']:.1f} workpieces/week (baseline: {v['baseline']})\n"

        # Consistency
        if 'CONSISTENCY' in latest_gauges:
            c = latest_gauges['CONSISTENCY']
            response += f"🎯 Consistency: {c['value']:.2f} (baseline: {c['baseline']})\n"

        # Procrastination
        if 'PROCRASTINATION' in latest_gauges:
            p = latest_gauges['PROCRASTINATION']
            response += f"⏰ Procrastination: {p['value']:.2f} (baseline: {p['baseline']})\n"

        # Overload
        if 'OVERLOAD' in latest_gauges:
            o = latest_gauges['OVERLOAD']
            response += f"📈 Overload: {o['value']:.2f} (baseline: {o['baseline']})\n"

        # Overall assessment
        response += "\n🎖️ ASSESSMENT:\n"

        if latest_gauges:
            # Simple assessment logic
            velocity_good = latest_gauges.get('VELOCITY', {}).get('value', 0) >= 1
            consistency_good = latest_gauges.get('CONSISTENCY', {}).get('value', 0) >= 0.5
            procrastination_good = latest_gauges.get('PROCRASTINATION', {}).get('value', 0) <= 0.6
            overload_good = latest_gauges.get('OVERLOAD', {}).get('value', 0) <= 1.25

            good_metrics = sum([velocity_good, consistency_good, procrastination_good, overload_good])
            total_metrics = len([k for k in latest_gauges.keys() if k in ['VELOCITY', 'CONSISTENCY', 'PROCRASTINATION', 'OVERLOAD']])

            if good_metrics >= total_metrics * 0.75:
                response += "Excellent performance! Keep up the great work."
            elif good_metrics >= total_metrics * 0.5:
                response += "Good performance with room for improvement."
            else:
                response += "Some areas need attention. Consider the suggestions above."

        return response

    def _handle_general_conversation(self, input_text: str) -> str:
        """Handle general conversational input."""
        input_lower = input_text.lower()

        # Greeting responses
        if any(word in input_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good afternoon']):
            return f"Hello! I'm TASKSMITH, your autonomous personal operations system. Current autonomy level: {self.current_autonomy_level.value}. How can I help you manage your goals today?"

        # Thanks responses
        elif any(word in input_lower for word in ['thank', 'thanks', 'appreciate']):
            return "You're welcome! I'm here to help you achieve your goals through accountable, autonomous productivity."

        # Question about system
        elif any(word in input_lower for word in ['what are you', 'who are you', 'what do you do']):
            return "I'm TASKSMITH, an autonomous AI system designed to help you manage goals and tasks. I operate with strict safety boundaries and complete user control. I can create blueprints (goals), manage workpieces (tasks), track performance, and provide intelligent suggestions."

        # Unknown input
        else:
            return f"I understand you're asking about: '{input_text}'. I'm still learning to handle all types of requests. Try 'help' to see available commands, or try creating a blueprint with 'create blueprint for [goal]'."

    def _extract_title_from_text(self, text: str, patterns: List[str]) -> Optional[str]:
        """Extract title from text using given patterns."""
        text_lower = text.lower()

        for pattern in patterns:
            if pattern in text_lower:
                # Extract everything after the pattern
                start_idx = text_lower.find(pattern) + len(pattern)
                title = text[start_idx:].strip()

                # Clean up the title
                title = title.rstrip('?.!')
                if title:
                    # Capitalize first letter of each word
                    return ' '.join(word.capitalize() for word in title.split())

        return None

    def _extract_deadline_from_text(self, text: str) -> Optional[datetime]:
        """Extract deadline hints from text."""
        text_lower = text.lower()

        # Simple deadline extraction - could be enhanced
        if 'today' in text_lower:
            return datetime.now(timezone.utc).replace(hour=23, minute=59, second=59)
        elif 'tomorrow' in text_lower:
            return datetime.now(timezone.utc) + timedelta(days=1)
        elif 'week' in text_lower or 'next week' in text_lower:
            return datetime.now(timezone.utc) + timedelta(days=7)
        elif 'month' in text_lower:
            return datetime.now(timezone.utc) + timedelta(days=30)
        else:
            # Default to 1 week from now
            return datetime.now(timezone.utc) + timedelta(days=7)

    def _extract_effort_from_text(self, text: str) -> Optional[float]:
        """Extract effort estimate from text."""
        import re

        # Look for patterns like "2 hours", "3h", "4.5 hours"
        hour_patterns = [
            r'(\d+(?:\.\d+)?)\s*hours?',
            r'(\d+(?:\.\d+)?)\s*hrs?',
            r'(\d+(?:\.\d+)?)\s*h\b'
        ]

        for pattern in hour_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return float(match.group(1))

        # Default estimates based on keywords
        text_lower = text.lower()
        if any(word in text_lower for word in ['quick', 'simple', 'small', 'short']):
            return 1.0
        elif any(word in text_lower for word in ['medium', 'moderate', 'average']):
            return 4.0
        elif any(word in text_lower for word in ['large', 'big', 'complex', 'major']):
            return 8.0
        else:
            return 4.0  # Default
