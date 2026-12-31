"""Sphinx naj pri uvozu modelov ne potrebuje delujočega strežnika."""

import os
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET"] = "documentation-only"
project = "FitTrack"
extensions = ["sphinx.ext.autodoc", "sphinx.ext.napoleon"]
exclude_patterns = ["_build"]
language = "sl"

# Naloži preslikave SQLAlchemy pred pregledovanjem razredov v autodoc.

import_module("app.models.users")
if (Path(__file__).resolve().parents[1] / "app/routers/runs.py").exists():
    import_module("app.routers.runs")


def add_runs(app, docname, source):
    """Dodaj dokumentacijo teka šele po vključitvi modula."""
    if docname == "index" and "app.routers.runs" in sys.modules:
        source[0] += """
Tek
---

.. automodule:: app.routers.runs
   :members: create_run, history, share, weekly, leaderboard, week
"""


def setup(app):
    app.connect("source-read", add_runs)
