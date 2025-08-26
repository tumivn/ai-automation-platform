#!/bin/bash

echo "🚀 Starting AI Automation Platform..."
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cat > .env << EOF
AIRFLOW_UID=50000
AIRFLOW_PROJ_DIR=.

# OpenAI Configuration (update with your API key)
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
    echo "✅ .env file created. Please update OPENAI_API_KEY before continuing."
    echo ""
fi

# Initialize Airflow if needed
echo "📦 Initializing Airflow..."
docker compose up airflow-init

# Start all services
echo "🔧 Starting all services..."
docker compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to initialize..."
sleep 10

# Check service health
echo ""
echo "🔍 Checking service status..."
docker compose ps

echo ""
echo "✅ Platform started successfully!"
echo ""
echo "📌 Access points:"
echo "   • Airflow UI: http://localhost:8080 (user: airflow, password: airflow)"
echo "   • RabbitMQ Management: http://localhost:15672 (user: admin, password: admin)"
echo ""
echo "📝 Next steps:"
echo "   1. Update OPENAI_API_KEY in .env file if not done"
echo "   2. Restart services: docker-compose restart"
echo "   3. Run demo: python scripts/simulate_bug_fix.py"
echo ""
echo "🛑 To stop: docker-compose down"