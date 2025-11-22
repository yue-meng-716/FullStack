"""routes package

Exports:
 - content: Blueprint for content/display routes
"""
from .content import content  # re-export blueprint

__all__ = ["content"]
