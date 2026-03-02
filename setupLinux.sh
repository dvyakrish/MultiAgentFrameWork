#!/bin/bash
set -e

echo " Checking Python version..."
PYVER=$(python3.11 --version 2>/dev/null || true)
if [[ -z "$PYVER" ]]; then
  echo " Python 3.11 not found. Please install Python 3.11 before running this script."
  exit 1
fi
echo " Found $PYVER"

echo " Creating virtual environment (venv311)..."
python3.11 -m venv venv311

echo " Activating venv..."
source venv311/bin/activate

echo " Upgrading pip/setuptools/wheel..."
python -m pip install --upgrade pip setuptools wheel

echo " Installing project requirements..."
pip install -r PreReq-Requirment.txt

echo " Installing Playwright browsers..."
python -m playwright install

echo " Checking Node.js and npx availability..."
if ! command -v node >/dev/null 2>&1; then
  echo " Node.js not found. Please install Node.js (>=18) from https://nodejs.org/"
  exit 1
fi
if ! command -v npx >/dev/null 2>&1; then
  echo " npx not found. Please ensure Node.js installation includes npm/npx."
  exit 1
fi
echo " Node.js and npx are available"

echo " Setup complete!"
echo " Activate venv with: source venv311/bin/activate"
echo " Run pipeline with: python run_pipeline.py"
