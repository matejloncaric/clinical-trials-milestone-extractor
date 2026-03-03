"""Configuration for the data extraction pipeline.

This module provides default settings that can be overridden via command-line arguments.
For most use cases, you'll pass input/output paths directly to the pipeline.
"""

from pathlib import Path

# Default paths (optional - command-line arguments will override these)
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"

# Default sheet name for Excel input (override if needed)
SHEET_NAME = "Sheet1"
