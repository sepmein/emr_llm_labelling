# Setup script for EMR LLM Labelling using uv (Windows)

Write-Host "🚀 EMR LLM Labelling - Setup with uv" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Check if uv is installed
try {
    $uvVersion = uv --version
    Write-Host "✅ uv is installed ($uvVersion)" -ForegroundColor Green
    Write-Host ""
} catch {
    Write-Host "❌ uv is not installed" -ForegroundColor Red
    Write-Host ""
    Write-Host "Install uv with:" -ForegroundColor Yellow
    Write-Host '  powershell -c "irm https://astral.sh/uv/install.ps1 | iex"' -ForegroundColor Yellow
    Write-Host ""
    exit 1
}

# Create virtual environment
Write-Host "📦 Creating virtual environment..." -ForegroundColor Cyan
uv venv
Write-Host "✅ Virtual environment created" -ForegroundColor Green
Write-Host ""

# Install dependencies
Write-Host "📥 Installing dependencies..." -ForegroundColor Cyan
uv pip install -e .
Write-Host "✅ Dependencies installed" -ForegroundColor Green
Write-Host ""

# Check if .env exists
if (-not (Test-Path .env)) {
    Write-Host "📝 Creating .env file..." -ForegroundColor Cyan
    Copy-Item .env.example .env
    Write-Host "✅ .env file created" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  Please edit .env and add your API keys" -ForegroundColor Yellow
} else {
    Write-Host "✅ .env file already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "🎉 Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Activate the virtual environment:" -ForegroundColor White
Write-Host "     .venv\Scripts\activate" -ForegroundColor Yellow
Write-Host ""
Write-Host "  2. Edit .env with your API keys" -ForegroundColor White
Write-Host ""
Write-Host "  3. Start the EMR API server:" -ForegroundColor White
Write-Host "     cd e:/emr_llm; docker-compose up -d" -ForegroundColor Yellow
Write-Host ""
Write-Host "  4. Run an example:" -ForegroundColor White
Write-Host "     python example_workflow.py" -ForegroundColor Yellow
Write-Host ""
