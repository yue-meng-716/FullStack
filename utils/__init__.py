"""utils package

Exports:
 - auth: Blueprint for authentication routes
"""
from .auth import auth  # re-export blueprint

__all__ = ["auth"]
