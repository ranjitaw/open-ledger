# cli/__init__.py

# Explicitly expose your main entry point functions
from .commands import register_commands
from .event_listeners import register_listeners

# Define what is accessible when using 'from cli import *'
__all__ = [
    "register_commands",
    "register_listeners"
]
