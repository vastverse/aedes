#!/bin/bash
#
# INSTALLATION QUICK REFERENCE
# Run these exact commands to get everything working on macOS
#

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║ AEDES MQTT Testing - Quick Installation Commands              ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

echo "📋 YOUR CURRENT ERRORS:"
echo "  ✗ docker: command not found"
echo "  ✗ ModuleNotFoundError: No module named 'pandas'"
echo ""

echo "═══════════════════════════════════════════════════════════════════"
echo "🚀 FASTEST FIX (Copy & Paste These Commands)"
echo "═══════════════════════════════════════════════════════════════════"
echo ""

echo "Step 1: Install Homebrew (if you don't have it)"
echo "─────────────────────────────────────────────"
echo ""
echo '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
echo ""
echo "Press Enter after Homebrew finishes installing."
echo ""

echo "Step 2: Install Docker"
echo "──────────────────────"
echo ""
echo "brew install --cask docker"
echo ""
echo "Then:"
echo "  • Open Docker Desktop from Applications (/Applications/Docker.app)"
echo "  • Wait 30 seconds for Docker to start"
echo ""

echo "Step 3: Install Python packages"
echo "────────────────────────────────"
echo ""
echo "python3 -m pip install pandas matplotlib numpy"
echo ""

echo "Step 4: Verify everything is installed"
echo "───────────────────────────────────────"
echo ""
echo "docker --version"
echo "python3 --version"
echo "python3 -c \"import pandas; print('pandas OK')\""
echo ""

echo "═══════════════════════════════════════════════════════════════════"
echo "⚡ AUTOMATED INSTALLATION"
echo "═══════════════════════════════════════════════════════════════════"
echo ""

echo "Or run the automatic setup script:"
echo ""
echo "cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes"
echo "./setup-environment.sh"
echo ""

echo "═══════════════════════════════════════════════════════════════════"
echo "🧪 THEN RUN YOUR TEST"
echo "═══════════════════════════════════════════════════════════════════"
echo ""

echo "python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100"
echo "docker-compose up"
echo ""

echo "═══════════════════════════════════════════════════════════════════"
echo "📖 DETAILED HELP"
echo "═══════════════════════════════════════════════════════════════════"
echo ""
echo "See INSTALLATION.md for:"
echo "  • Detailed installation steps"
echo "  • Troubleshooting common errors"
echo "  • System requirements"
echo "  • Alternative installation methods"
echo ""
