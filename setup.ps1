# Stop on errors
$ErrorActionPreference = "Stop"

Write-Host "=== Checking Python 3.12 installation ==="
$pyver = & py -3.12 --version 2>$null
if (-not $pyver) {
    Write-Host " Python 3.12 not found. Please install Python 3.12 before running this script."
    exit 1
}
Write-Host " Found $pyver"

Write-Host "=== Cleaning up old virtual environment (venv312) if exists ==="
if (Test-Path ".\venv312") {
    Remove-Item -Recurse -Force ".\venv312"
    Write-Host " Old venv removed."
}

Write-Host "=== Creating new virtual environment (venv312) ==="
& py -3.12 -m venv venv312

Write-Host "=== Activating venv ==="
& .\venv312\Scripts\activate

Write-Host "=== Upgrading pip/setuptools/wheel ==="
python -m pip install --upgrade pip setuptools wheel

Write-Host "=== Installing project requirements ==="
pip install -r PreReq-Requirment.txt

Write-Host "=== Installing Playwright browsers ==="
python -m playwright install

Write-Host "=== Checking Node.js and npx availability ==="
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host " Node.js not found. Please install Node.js (>=18) from https://nodejs.org/"
    exit 1
}
if (-not (Get-Command npx -ErrorAction SilentlyContinue)) {
    Write-Host " npx not found. Please ensure Node.js installation includes npm/npx."
    exit 1
}
Write-Host " Node.js and npx are available."

Write-Host "=== Checking Rust/Cargo availability (for tokenizers builds) ==="
if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) {
    Write-Host " Cargo not found. If pip ever falls back to compiling tokenizers, install Rust via https://rustup.rs/"
} else {
    $rustver = & cargo --version
    Write-Host " Found $rustver"
}

Write-Host "=== Verifying critical Python packages ==="
python -c "import torch, tokenizers, transformers, faiss, sentence_transformers; \
print('Torch:', torch.__version__, 
      'Tokenizers:', tokenizers.__version__, 
      'Transformers:', transformers.__version__, 
      'FAISS:', faiss.__version__, 
      'Sentence-Transformers:', sentence_transformers.__version__)"

Write-Host " Playwright version:"
python -m playwright --version

Write-Host "=== Setup complete! ==="
Write-Host " Activate venv with: .\venv312\Scripts\activate"
Write-Host " Run pipeline with: python run_pipeline.py"
