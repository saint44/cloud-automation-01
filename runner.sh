#!/usr/bin/env bash
set -euo pipefail
python -V
pip install -r requirements.txt
python Run.py
