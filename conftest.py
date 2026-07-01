"""Ensures the repo root is importable regardless of how pytest is invoked,
so `AbletonMCP_Remote_Script` and `MCP_Server` resolve as top-level packages.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
