#!/bin/bash
# AI Automation Platform - One-Click Startup Script
# This script starts the platform and verifies everything is ready

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
BOLD='\033[1m'
NC='\033[0m' # No Color

echo -e "${BOLD}${BLUE}"
echo "🤖 AI Automation Platform - Startup Script"
echo "=========================================="
echo -e "${NC}"

# Check if Docker and Docker Compose are available
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker not found. Please install Docker first.${NC}"
    exit 1
fi

if ! docker compose version &> /dev/null; then
    echo -e "${RED}❌ Docker Compose not found. Please install Docker Compose first.${NC}"
    exit 1
fi

# Check if we're in the right directory
if [[ ! -f "docker-compose.yml" ]]; then
    echo -e "${RED}❌ docker-compose.yml not found. Please run this script from the ai-automation-platform directory.${NC}"
    exit 1
fi

# Check if .env file exists, if not create basic one
if [[ ! -f ".env" ]]; then
    echo -e "${YELLOW}⚠️  No .env file found. Creating basic configuration...${NC}"
    cat > .env << EOF
AIRFLOW_UID=50000
AIRFLOW_PROJ_DIR=.

# OpenAI Configuration (update with your API key for full LLM features)
OPENAI_API_KEY=your_openai_api_key_here

# RabbitMQ Configuration
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=admin
RABBITMQ_PASS=admin

# Airflow Configuration
AIRFLOW_USER=airflow
AIRFLOW_PASSWORD=airflow
EOF
    echo -e "${GREEN}✅ Created .env file with default configuration${NC}"
    echo -e "${YELLOW}   💡 Edit .env to add your OpenAI API key for full LLM capabilities${NC}"
fi

# Start the platform
echo -e "${BLUE}🚀 Starting AI Automation Platform...${NC}"
echo -e "   This will take 5-8 minutes on first run (installing LLM packages)"
echo ""

# Start services with retry logic
echo -e "${BLUE}   📦 Starting core services first...${NC}"
if ! docker compose up -d --no-deps postgres redis rabbitmq; then
    echo -e "${RED}❌ Failed to start core services. Trying alternative approach...${NC}"
    docker compose down >/dev/null 2>&1
    docker compose up -d postgres redis rabbitmq || {
        echo -e "${RED}❌ Failed to start core services. Check Docker and try manual setup.${NC}"
        echo -e "${YELLOW}   Manual command: docker compose up -d${NC}"
        exit 1
    }
fi

# Wait for core services
echo -e "${YELLOW}⏳ Waiting for core services (30 seconds)...${NC}"
sleep 30

# Start remaining services
echo -e "${BLUE}   🚀 Starting Airflow services...${NC}"
if ! docker compose up -d; then
    echo -e "${YELLOW}⚠️  Initial startup had issues, retrying...${NC}"
    docker compose up -d --force-recreate || {
        echo -e "${RED}❌ Failed to start all services.${NC}"
        echo -e "${YELLOW}   You can still try: python3 scripts/check_platform_ready.py${NC}"
        echo -e "${YELLOW}   Or check USER_GUIDE.md for troubleshooting${NC}"
    }
fi

# Wait for services to initialize
echo -e "${YELLOW}⏳ Waiting for services to initialize (60 seconds)...${NC}"
sleep 60

# Run readiness checker
echo -e "${BLUE}🔍 Running comprehensive readiness check...${NC}"
echo ""

if python3 scripts/check_platform_ready.py; then
    echo ""
    echo -e "${GREEN}${BOLD}🎉 SUCCESS: Platform is ready for use!${NC}"
    echo ""
    echo -e "${BOLD}Quick Access Links:${NC}"
    echo -e "${GREEN}  • Airflow UI: ${BLUE}http://localhost:8081${NC} (airflow/airflow)"
    echo -e "${GREEN}  • RabbitMQ UI: ${BLUE}http://localhost:15672${NC} (admin/admin)"
    echo ""
    echo -e "${BOLD}Next Steps:${NC}"
    echo -e "  1. Open Airflow UI to explore workflows"
    echo -e "  2. Check USER_GUIDE.md for detailed usage instructions"
    echo -e "  3. Add OpenAI API key to .env for full LLM features"
    echo ""
else
    echo ""
    echo -e "${YELLOW}⚠️  Platform startup completed with some limitations${NC}"
    echo -e "    Check the readiness report above for specific issues"
    echo ""
    echo -e "${BOLD}Troubleshooting:${NC}"
    echo -e "  • Wait a few more minutes and run: ${BLUE}python3 scripts/check_platform_ready.py${NC}"
    echo -e "  • Check logs: ${BLUE}docker compose logs${NC}"
    echo -e "  • See USER_GUIDE.md for detailed troubleshooting"
    echo ""
fi

echo -e "${BLUE}📚 For complete documentation, see USER_GUIDE.md${NC}"
echo -e "${BLUE}🛠️  To stop the platform: ${BOLD}docker compose down${NC}"