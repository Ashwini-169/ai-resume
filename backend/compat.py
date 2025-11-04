"""
Python 3.13 + SQLAlchemy compatibility fix.
Run this FIRST before importing anything from sqlalchemy.
"""
import sys
import typing

# Monkeypatch: suppress TypingOnly checks in Python 3.13
if sys.version_info >= (3, 13):
    original_generic_init = typing.Generic.__init_subclass__
    
    def patched_generic_init(cls, *args, **kwargs):
        try:
            return original_generic_init(*args, **kwargs)
        except AssertionError as e:
            if "TypingOnly" in str(e):
                return None  # Silently skip the check
            raise
    
    typing.Generic.__init_subclass__ = classmethod(patched_generic_init)

print("✓ Python 3.13 compatibility patch applied")
