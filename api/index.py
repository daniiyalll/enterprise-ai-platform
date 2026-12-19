"""Vercel serverless entry point: exposes the FastAPI ASGI app.

The backend package lives in ../backend, so add it to sys.path first.
All /api/* requests are rewritten here (see vercel.json); FastAPI keeps
handling its own /api/v1 routing.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.main import app  # noqa: E402,F401
