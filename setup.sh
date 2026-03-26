#!/bin/bash
# PingDB Installation Script
# Sets up the application with all dependencies and initial configuration
# Usage: bash setup.sh

set -e

echo "🚀 PingDB Installation Script"
echo "=============================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${BLUE}Checking Python version...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"
echo ""

# Create virtual environment
echo -e "${BLUE}Setting up Python virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Install dependencies
echo -e "${BLUE}Installing Python dependencies...${NC}"
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Create data directory
echo -e "${BLUE}Creating data directory...${NC}"
mkdir -p data
echo -e "${GREEN}✓ Data directory ready${NC}"
echo ""

# Create logs directory
echo -e "${BLUE}Creating logs directory...${NC}"
mkdir -p logs
echo -e "${GREEN}✓ Logs directory ready${NC}"
echo ""

# Initialize database
echo -e "${BLUE}Initializing database...${NC}"
python3 -c "
from src.database import Database
from src.config import config
db = Database(config.DB_PATH)
print(f'Database initialized at {config.DB_PATH}')
"
echo -e "${GREEN}✓ Database initialized${NC}"
echo ""

# Create .env file from example if it doesn't exist
if [ ! -f ".env" ]; then
    echo -e "${BLUE}Creating .env configuration file...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created (using defaults)${NC}"
    echo -e "${BLUE}  📝 Edit .env to customize configuration${NC}"
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi
echo ""

# Setup complete
echo "=============================="
echo -e "${GREEN}✓ Installation complete!${NC}"
echo ""
echo "📖 Next steps:"
echo "  1. Edit .env file to customize settings (optional)"
echo "  2. Run: source venv/bin/activate"
echo "  3. Run: python3 src/main.py"
echo ""
echo "🚀 For production deployment:"
echo "  - Run: bash cron-setup.sh (for cron scheduler)"
echo "  - Or: systemctl enable/start pingdb.service (for systemd)"
echo ""
