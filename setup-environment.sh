#!/bin/bash
#
# setup-environment.sh - Install all required dependencies for MQTT testing
# Checks for Docker, Python, and required Python packages
#

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  AEDES MQTT Testing - Environment Setup    ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════╝${NC}\n"

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo -e "${YELLOW}Note: Setup script optimized for macOS${NC}"
fi

# ============================================================================
# 1. CHECK & INSTALL DOCKER
# ============================================================================

echo -e "${BLUE}[1/3] Checking Docker...${NC}"

if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    echo -e "${GREEN}✓ Docker is installed: $DOCKER_VERSION${NC}\n"
else
    echo -e "${RED}✗ Docker not found${NC}"
    echo -e "${YELLOW}Installing Docker for macOS...${NC}\n"
    
    echo "Option 1: Install Docker Desktop (GUI)"
    echo "  • Download from: https://www.docker.com/products/docker-desktop"
    echo "  • Or use Homebrew: brew install --cask docker"
    echo ""
    echo "Option 2: Install Docker via Homebrew (CLI only)"
    echo "  • brew install docker docker-compose"
    echo ""
    echo -e "${YELLOW}Please install Docker and run this script again.${NC}\n"
    
    # Try to install via Homebrew if available
    if command -v brew &> /dev/null; then
        read -p "Install Docker via Homebrew? (y/n) " -t 10 response || response="n"
        if [[ "$response" =~ ^[Yy]$ ]]; then
            echo "Installing Docker..."
            brew install docker docker-compose
            echo -e "${GREEN}✓ Docker installed via Homebrew${NC}\n"
        else
            echo -e "${RED}Cannot continue without Docker. Please install manually.${NC}\n"
            exit 1
        fi
    else
        echo -e "${RED}Homebrew not found. Please install Docker Desktop manually.${NC}\n"
        exit 1
    fi
fi

# Verify Docker daemon is running
if ! docker ps &> /dev/null; then
    echo -e "${YELLOW}⚠ Docker daemon is not running${NC}"
    echo "Please start Docker Desktop or run: sudo dockerd"
    exit 1
fi

# ============================================================================
# 2. CHECK & INSTALL PYTHON 3
# ============================================================================

echo -e "${BLUE}[2/3] Checking Python 3...${NC}"

if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓ Python 3 is installed: $PYTHON_VERSION${NC}\n"
else
    echo -e "${RED}✗ Python 3 not found${NC}"
    echo -e "${YELLOW}Installing Python 3...${NC}\n"
    
    if command -v brew &> /dev/null; then
        read -p "Install Python 3 via Homebrew? (y/n) " -t 10 response || response="n"
        if [[ "$response" =~ ^[Yy]$ ]]; then
            echo "Installing Python 3..."
            brew install python3
            echo -e "${GREEN}✓ Python 3 installed${NC}\n"
        else
            echo -e "${RED}Cannot continue without Python 3${NC}\n"
            exit 1
        fi
    else
        echo -e "${RED}Homebrew not found. Please install Python 3 manually.${NC}\n"
        exit 1
    fi
fi

# ============================================================================
# 3. CHECK & INSTALL PYTHON PACKAGES
# ============================================================================

echo -e "${BLUE}[3/3] Checking Python packages...${NC}"

REQUIRED_PACKAGES=("pandas" "matplotlib" "numpy")
MISSING_PACKAGES=()

for package in "${REQUIRED_PACKAGES[@]}"; do
    if python3 -c "import $package" 2>/dev/null; then
        echo -e "${GREEN}✓ $package${NC}"
    else
        echo -e "${RED}✗ $package${NC}"
        MISSING_PACKAGES+=("$package")
    fi
done

if [ ${#MISSING_PACKAGES[@]} -gt 0 ]; then
    echo ""
    echo -e "${YELLOW}Installing missing packages: ${MISSING_PACKAGES[*]}${NC}"
    
    # Try pip3 first
    if command -v pip3 &> /dev/null; then
        pip3 install "${MISSING_PACKAGES[@]}"
    else
        # Try pip
        if command -v pip &> /dev/null; then
            pip install "${MISSING_PACKAGES[@]}"
        else
            echo -e "${RED}pip/pip3 not found. Cannot install packages.${NC}"
            echo "Try: python3 -m pip install ${MISSING_PACKAGES[*]}"
            exit 1
        fi
    fi
    
    echo ""
    echo -e "${GREEN}✓ Packages installed${NC}\n"
else
    echo -e "${GREEN}✓ All required packages installed${NC}\n"
fi

# ============================================================================
# SUMMARY
# ============================================================================

echo -e "${BLUE}════════════════════════════════════════════${NC}"
echo -e "${GREEN}✓ Environment Setup Complete!${NC}"
echo -e "${BLUE}════════════════════════════════════════════${NC}\n"

echo "You can now run MQTT tests:"
echo ""
echo "  cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes"
echo "  python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100"
echo "  docker-compose up"
echo ""
echo "Or use the helper script:"
echo "  ./test-mqtt.sh 2 50 100"
echo ""
