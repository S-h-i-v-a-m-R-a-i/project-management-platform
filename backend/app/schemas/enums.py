from enum import Enum


class TaskStatus(str, Enum):
    todo = "Todo"
    in_progress = "In Progress"
    completed = "Completed"


class TaskPriority(str, Enum):
    low = "Low"
    medium = "Medium"
    high = "High"
