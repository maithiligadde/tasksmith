"""
NLP Handler Methods for TASKSMITH Engine

Additional handler methods for processing NLP-parsed intents.
These integrate with the advanced NLP module.
"""

from datetime import datetime, timezone, timedelta
from typing import Optional
from .models import Blueprint, Workpiece, BlueprintPriority, WorkpieceStatus, Action, DecisionType, AutonomyLevel


def get_status_value(obj):
    """Helper function to get status value from either enum or string."""
    if hasattr(obj, 'value'):
        return obj.value
    return obj


def handle_nlp_blueprint_creation(engine, parsed):
    """Handle blueprint creation from NLP-parsed input."""
    title = parsed.get_entity('title')
    
    if not title:
        return f"I understood you want to create a blueprint, but I couldn't extract the title. What would you like to name it?"
    
    priority = parsed.get_entity('priority') or 'MEDIUM'
    
    # Create blueprint (PHASE 3: EXECUTE with safety)
    blueprint = Blueprint(
        operator_id=engine.operator_id,
        title=title,
        description=None,
        priority=BlueprintPriority[priority] if priority in ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'] else BlueprintPriority.MEDIUM
    )
    
    engine.data.blueprints[blueprint.id] = blueprint
    engine.storage.save_data(engine.data)
    
    engine._log_decision(
        DecisionType.PLANNING,
        AutonomyLevel.OBSERVE,
        f"Created blueprint: {title} (parsed with NLP confidence: {parsed.confidence:.2f})",
        parsed.confidence,
        [Action(
            type="CREATE_BLUEPRINT",
            target_id=blueprint.id,
            description=f"Created blueprint '{title}'",
            parameters={'title': title, 'priority': priority}
        )]
    )
    
    return f"[OK] Blueprint '{title}' created successfully! (Confidence: {parsed.confidence:.0%})"


def handle_nlp_workpiece_creation(engine, parsed):
    """Handle workpiece creation from NLP-parsed input."""
    if not engine.data.blueprints:
        return "You need to create a blueprint first before adding workpieces. Try: 'create blueprint for [goal]'"
    
    title = parsed.get_entity('title')
    
    if not title:
        return f"I understood you want to create a workpiece, but I couldn't extract the title. What would you like to name it?"
    
    # Get blueprint (use first one for now)
    blueprint_id = list(engine.data.blueprints.keys())[0]
    
    # Extract entities from NLP
    deadline = parsed.get_entity('deadline') or datetime.now(timezone.utc) + timedelta(days=7)
    effort = parsed.get_entity('effort') or 4.0
    priority = parsed.get_entity('priority')
    
    # Create workpiece (PHASE 3: EXECUTE with safety)
    workpiece = Workpiece(
        blueprint_id=blueprint_id,
        title=title,
        deadline=deadline,
        estimated_effort=effort,
        priority=8 if priority == 'HIGH' else 3 if priority == 'LOW' else 5,
        status=WorkpieceStatus.PLANNED
    )
    
    engine.data.workpieces[workpiece.id] = workpiece
    engine.storage.save_data(engine.data)
    
    engine._log_decision(
        DecisionType.PLANNING,
        AutonomyLevel.OBSERVE,
        f"Created workpiece: {title} (parsed with NLP confidence: {parsed.confidence:.2f})",
        parsed.confidence,
        [Action(
            type="CREATE_WORKPIECE",
            target_id=workpiece.id,
            description=f"Created workpiece '{title}'",
            parameters={'title': title, 'effort': effort}
        )]
    )
    
    return f"[OK] Workpiece '{title}' created! Effort: {effort}h, Due: {deadline.strftime('%Y-%m-%d')} (Confidence: {parsed.confidence:.0%})"


def handle_nlp_workpiece_completion(engine, parsed):
    """Handle workpiece completion from NLP-parsed input."""
    target = parsed.get_entity('target')
    
    if not target:
        return "I understood you want to complete something, but couldn't identify what. Please be more specific."
    
    # Find matching workpieces
    matching = []
    target_lower = target.lower()
    
    for wp in engine.data.workpieces.values():
        # Handle both enum and string status values
        wp_status = get_status_value(wp.status)
        if wp_status != 'COMPLETED':
            if target_lower in wp.title.lower():
                matching.append(wp)
    
    if not matching:
        return f"I couldn't find an active workpiece matching '{target}'. Check 'status' to see your workpieces."
    
    if len(matching) > 1:
        titles = [w.title for w in matching[:3]]
        return f"Found {len(matching)} matches: {', '.join(titles)}. Please be more specific."
    
    # Complete the workpiece (PHASE 3: EXECUTE with safety)
    workpiece = matching[0]
    workpiece.status = WorkpieceStatus.COMPLETED
    workpiece.completed_at = datetime.now(timezone.utc)
    workpiece.actual_effort = workpiece.estimated_effort
    workpiece.update_timestamp()
    
    engine.storage.save_data(engine.data)
    
    engine._log_decision(
        DecisionType.PLANNING,
        AutonomyLevel.OBSERVE,
        f"Completed workpiece: {workpiece.title} (parsed with NLP confidence: {parsed.confidence:.2f})",
        parsed.confidence,
        [Action(
            type="COMPLETE_WORKPIECE",
            target_id=workpiece.id,
            description=f"Completed workpiece '{workpiece.title}'",
            parameters={'actual_effort': workpiece.actual_effort}
        )]
    )
    
    return f"🎉 Workpiece '{workpiece.title}' completed! Great job! (Confidence: {parsed.confidence:.0%})"


def handle_list_blueprints(engine):
    """Handle request to list blueprints."""
    if not engine.data.blueprints:
        return "You don't have any blueprints yet. Create one with: 'create blueprint for [goal]'"
    
    response = f"📋 YOUR BLUEPRINTS ({len(engine.data.blueprints)}):\n\n"
    
    for bp in engine.data.blueprints.values():
        workpiece_count = len([w for w in engine.data.workpieces.values() if w.blueprint_id == bp.id])
        status_icon = "✅" if get_status_value(bp.status) == "COMPLETED" else "🎯"
        response += f"{status_icon} {bp.title}\n"
        response += f"   Priority: {get_status_value(bp.priority)}, Workpieces: {workpiece_count}\n\n"
    
    return response


def handle_list_workpieces(engine):
    """Handle request to list workpieces."""
    # Handle both enum and string status values
    active = [w for w in engine.data.workpieces.values() if get_status_value(w.status) != 'COMPLETED']
    
    if not active:
        return "You don't have any active workpieces. Create one with: 'create workpiece for [task]'"
    
    response = f"📝 YOUR ACTIVE WORKPIECES ({len(active)}):\n\n"
    
    for wp in sorted(active, key=lambda w: w.deadline)[:10]:
        days_left = (wp.deadline - datetime.now(timezone.utc)).days
        status_icon = "🔴" if days_left < 0 else "🟡" if days_left < 3 else "🟢"
        response += f"{status_icon} {wp.title}\n"
        response += f"   Status: {get_status_value(wp.status)}, Due in {days_left} days\n\n"
    
    return response


def handle_delete_request(engine, parsed):
    """Handle deletion request - requires confirmation (SAFETY)."""
    target = parsed.get_entity('target')
    
    if not target:
        return "I understood you want to delete something, but couldn't identify what. Please specify what you want to delete."
    
    # SAFETY: Deletion requires explicit confirmation
    return f"⚠️ DELETE REQUEST DETECTED\n\nYou want to delete '{target}'.\n\nFor safety, deletion requires explicit confirmation:\n\n1. Type 'confirm delete {target}' to proceed\n2. Type 'cancel' to abort\n\nThis action will move items to ABANDONED status (reversible)."


def handle_update_request(engine, parsed):
    """Handle update request."""
    target = parsed.get_entity('target')
    
    if not target:
        return "I understood you want to update something, but couldn't identify what. Please specify what you want to update and how."
    
    return f"I understand you want to update '{target}'. What would you like to change? (e.g., 'change deadline to Friday', 'increase priority', 'reduce effort to 2 hours')"


def handle_unknown_with_suggestions(engine, parsed):
    """Handle unknown intent with intelligent suggestions."""
    raw_text = parsed.raw_text
    
    # Provide context-aware help
    if not engine.data.blueprints:
        return f"I'm not sure what you mean by '{raw_text}', but I notice you don't have any blueprints yet. Try starting with:\n\n'create blueprint for [your goal]'\n\nFor example: 'create blueprint for learning Python'"
    
    elif not engine.data.workpieces:
        return f"I'm not sure what you mean by '{raw_text}', but you have blueprints without workpieces. Try:\n\n'create workpiece for [specific task]'\n\nFor example: 'create workpiece for setting up development environment'"
    
    else:
        return f"I'm not quite sure what you mean by '{raw_text}'. Here's what I can help with:\n\n• Create goals: 'create blueprint for X'\n• Add tasks: 'create workpiece for Y'\n• Check progress: 'status' or 'analytics'\n• Get help: 'help' or 'what can you do'\n\nTry rephrasing, or type 'help' for full command list!"
