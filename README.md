# AI Automation Platform

An event-driven workflow automation platform that combines Apache Airflow, RabbitMQ, and AI orchestration to create intelligent, adaptive workflows.

## 🎯 Key Features

- **Event-Driven Architecture**: Workflows triggered by business events via RabbitMQ pub/sub
- **AI Orchestration**: Embedded AI agents within workflows for dynamic task execution
- **Workflow Chaining**: Workflows communicate through events, enabling complex automation chains
- **Adaptive Execution**: AI determines execution paths based on runtime conditions

## 🏗️ Architecture

```
Airflow Scheduler → Workflows (with AI Orchestrators) → RabbitMQ Events → Trigger Other Workflows
```

### Core Components

1. **Apache Airflow**: Workflow scheduling and management
2. **RabbitMQ**: Message broker for event-driven communication
3. **AI Orchestrators**: LangChain-based agents for dynamic decision making
4. **PostgreSQL**: Airflow metadata storage
5. **Redis**: Celery broker for distributed task execution

## 📁 Project Structure

```
ai-automation-platform/
├── airflow/
│   ├── dags/                 # Workflow definitions
│   ├── plugins/              # Custom Airflow plugins
│   └── config/               # Airflow configuration
├── services/
│   ├── ai_orchestrator/      # AI orchestration logic
│   ├── publishers/           # RabbitMQ event publishers
│   └── subscribers/          # RabbitMQ event subscribers
├── docker/                   # Docker configurations
├── scripts/                  # Utility scripts
├── tests/                    # Test suites
└── docker-compose.yml        # Container orchestration
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.10+
- OpenAI API Key (for AI orchestration)

### Installation

1. **Clone the repository**
```bash
cd ai-automation-platform
```

2. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

3. **Start the platform**
```bash
# Start all services
docker-compose up -d

# Wait for services to initialize (about 30 seconds)
docker-compose logs -f airflow-init
```

4. **Access the interfaces**
- Airflow UI: http://localhost:8080 (user: airflow, password: airflow)
- RabbitMQ Management: http://localhost:15672 (user: admin, password: admin)

## 📋 Demo Scenarios

### Scenario 1: Bug Fix → Automated Testing

This workflow demonstrates CI/CD automation with AI-driven test selection:

1. **Trigger**: Simulate a bug fix event
```bash
python scripts/simulate_bug_fix.py
```

2. **Workflow Chain**:
   - Code analysis workflow receives bug.fixed event
   - AI analyzes code changes and determines test scope
   - Tests are executed based on AI strategy
   - Results published as tests.passed/tests.failed event
   - Build/deploy workflow triggered on success

### Scenario 2: User Registration → Personalized Activation

This workflow shows user engagement automation:

1. **Trigger**: Simulate user registration
```bash
python scripts/simulate_user_registration.py
```

2. **Workflow Chain**:
   - Registration workflow publishes user.registered event
   - Activation workflow receives event
   - AI personalizes email content based on user profile
   - Email sent with personalized content
   - Follow-up workflows scheduled

## 🛠️ Development

### Running Individual Components

```bash
# Start only RabbitMQ
docker-compose up -d rabbitmq

# Start only Airflow
docker-compose up -d airflow-webserver airflow-scheduler

# View logs
docker-compose logs -f [service-name]
```

### Creating New Workflows

1. **Create DAG file** in `airflow/dags/`
2. **Define AI orchestrator** if needed
3. **Set up event subscriptions** using EventSubscriber
4. **Publish events** for downstream workflows

Example workflow structure:
```python
from services.ai_orchestrator.base_orchestrator import WorkflowOrchestrator
from services.subscribers.event_subscriber import WorkflowEventSubscriber
from services.publishers.event_publisher import WorkflowEventPublisher

# Define workflow with AI orchestration
orchestrator = WorkflowOrchestrator(
    name="MyOrchestrator",
    description="Orchestrates my workflow"
)

# Register tools for AI to use
orchestrator.register_tool(...)

# Subscribe to events
subscriber = WorkflowEventSubscriber()
message = subscriber.check_for_message('my_queue')

# Publish events for other workflows
publisher = WorkflowEventPublisher()
publisher.publish_event('my.event', data)
```

## 📊 Monitoring

### View Workflow Execution
1. Open Airflow UI at http://localhost:8080
2. Navigate to DAGs view
3. Click on a DAG to see execution history
4. View logs for detailed execution info

### Monitor Message Flow
1. Open RabbitMQ Management at http://localhost:15672
2. Navigate to Queues tab
3. View message rates and queue depths
4. Check exchanges for routing patterns

## 🧪 Testing

### Run Tests
```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_orchestrator.py

# Run with coverage
pytest --cov=services tests/
```

### Simulate Events
```bash
# Simulate various events
python scripts/event_simulator.py --event bug.fixed
python scripts/event_simulator.py --event user.registered
python scripts/event_simulator.py --event payment.processed
```

## 📝 Configuration

### Airflow Configuration
Edit `airflow/airflow.cfg` or set environment variables in `docker-compose.yml`

### RabbitMQ Configuration
Edit `rabbitmq/rabbitmq.conf` for advanced settings

### AI Model Configuration
Set in `.env`:
```
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-3.5-turbo
```

## 🔧 Troubleshooting

### Common Issues

1. **Services not starting**
```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs [service-name]

# Restart services
docker-compose restart
```

2. **Workflows not triggering**
- Check RabbitMQ queue bindings
- Verify event publishing
- Check Airflow sensor logs

3. **AI orchestration errors**
- Verify OpenAI API key
- Check API rate limits
- Review orchestrator logs

## 📚 Advanced Topics

### Custom AI Tools
Create custom tools for AI orchestrators:
```python
def my_custom_tool(context):
    # Tool implementation
    return result

orchestrator.register_tool(
    name="my_tool",
    func=my_custom_tool,
    description="What this tool does"
)
```

### Event Patterns
Use topic patterns for flexible event routing:
- `user.*` - All user events
- `*.failed` - All failure events
- `payment.#` - Payment and sub-events

### Scaling
- Add more Airflow workers: Scale `airflow-worker` service
- RabbitMQ clustering: Configure cluster in `rabbitmq.conf`
- Database optimization: Use external PostgreSQL

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes and test
4. Submit pull request

## 📄 License

MIT License - See LICENSE file for details

## 🆘 Support

- Documentation: See `/docs` folder
- Issues: GitHub Issues
- Community: Discussions tab

---

Built with ❤️ for intelligent workflow automation