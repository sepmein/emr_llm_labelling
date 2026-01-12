#!/usr/bin/env bash
# Setup script for EMR LLM Labelling using uv

set -e

echo "🚀 EMR LLM Labelling - Setup with uv"
echo "===================================="
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed"
    echo ""
    echo "Install uv with:"
    echo "  macOS/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo "  Windows: powershell -c \"irm https://astral.sh/uv/install.ps1 | iex\""
    echo ""
    exit 1
fi

echo "✅ uv is installed ($(uv --version))"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
uv venv
echo "✅ Virtual environment created"
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
uv pip install -e .
echo "✅ Dependencies installed"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  Please edit .env and add your API keys"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Activate the virtual environment:"
echo "     source .venv/bin/activate  (macOS/Linux)"
echo "     .venv\\Scripts\\activate     (Windows)"
echo ""
echo "  2. Edit .env with your API keys"
echo ""
echo "  3. Start the EMR API server:"
echo "     cd e:/emr_llm && docker-compose up -d"
echo ""
echo "  4. Run an example:"
echo "     python example_workflow.py"
echo ""
