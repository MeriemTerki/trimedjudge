$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$env:PYTHONPATH = "src"
python -m pip install -q numpy pyyaml python-dotenv matplotlib openai
python -m sedl.validate_items
python -m sedl.run --no-resume
python -m pytest -q
Write-Host "Done. Open results\sedl-pilot\REPORT.md"
