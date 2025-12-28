"""
TASKSMITH - Autonomous Personal Operations System

A production-grade AI operations manager that prioritizes accountability
through metrics-driven interventions.
"""

__version__ = "0.1.0"
__author__ = "TASKSMITH Development Team"
__description__ = "Quietly shaping your day, one honest metric at a time"

from .models import TasksmithData, Blueprint, Workpiece, ForgePlan, Gauge, TemperingReport, DecisionLog
from .storage import Storage
from .engine import TasksmithEngine
from .main import main

__all__ = [
    'TasksmithData',
    'Blueprint',
    'Workpiece',
    'ForgePlan',
    'Gauge',
    'TemperingReport',
    'DecisionLog',
    'Storage',
    'TasksmithEngine',
    'main'
]
