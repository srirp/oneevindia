"""
Pytest configuration for backend tests.

Adds the backend directory to sys.path so `app` package imports work
regardless of the working directory pytest is invoked from.
"""

import os
import sys

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)