# AI Automation Platform - User Guide

## 🚀 Getting Started Guide

This guide will walk you through setting up and running the AI automation platform with event-driven workflows and LLM integration.

---

## 📋 Prerequisites

### System Requirements
- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Memory**: Minimum 8GB RAM (16GB recommended)
- **Storage**: At least 5GB free disk space
- **Ports**: Ensure ports 5672, 8081, and 15672 are available

### Optional (for LLM features)
- **OpenAI API Key**: For full LLM capabilities
- **Internet Connection**: For LLM API calls

### Verification Commands
```bash
# Check Docker version
docker --version
# Should show: Docker version 20.10.0 or higher

# Check Docker Compose version
docker compose version
# Should show: Docker Compose version 2.0.0 or higher

# Check available memory
free -h
# Should show at least 8GB total memory

# Check port availability
netstat -tuln | grep -E ':(5672|8081|15672)'
# Should show no output (ports are free)
```

---

## 🛠️ Installation & Setup

### Step 1: Clone and Navigate to Project
```bash
# Navigate to the project directory
cd ai-automation-platform

# Verify project structure
ls -la
# Should see: docker-compose.yml, airflow/, services/, scripts/, etc.
```

### Step 2: Configure Environment Variables
```bash
# Copy environment template (if needed)
cp .env.example .env

# Edit environment file
nano .env
```

**Required Configuration**:
```bash
# Basic Configuration
AIRFLOW_UID=50000
AIRFLOW_PROJ_DIR=.

# RabbitMQ Configuration (default values work)
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=admin
RABBITMQ_PASS=admin

# Airflow Configuration (default values work)
AIRFLOW_USER=airflow
AIRFLOW_PASSWORD=airflow

# OpenAI Configuration (OPTIONAL - for LLM features)
# Replace with your actual API key for full LLM capabilities
OPENAI_API_KEY=your_openai_api_key_here
```

**⚠️ Important Notes**:
- Without OpenAI API key: Platform runs in "fallback mode" with intelligent rule-based decisions
- With OpenAI API key: Full LLM-powered intelligent workflow orchestration

### Step 3: Initialize and Start Platform
```bash
# Start all services (this will take 5-8 minutes on first run for package installation)
docker compose up -d

# 🎯 IMPORTANT: Use the automated readiness checker
# This script verifies everything is properly configured and ready
python3 scripts/check_platform_ready.py
```

**🟢 Platform Ready Indicators:**
The readiness checker will show:
- ✅ All Docker services healthy
- ✅ Web interfaces accessible  
- ✅ LLM packages installed in containers
- ✅ Airflow DAGs loaded and ready
- ✅ Event system operational
- ✅ End-to-end workflow test passed

**Expected Final Output**:
```
🎉 PLATFORM FULLY READY! 🎉
All systems operational. You can now:
  • Access Airflow UI: http://localhost:8081 (airflow/airflow)
  • Access RabbitMQ: http://localhost:15672 (admin/admin)
  • Run workflows via UI or API
  • Use full LLM capabilities (if API key configured)
```

**🟡 If Platform Shows "Partially Ready":**
```bash
# Wait a bit more for services to fully initialize (especially on first run)
sleep 30
python3 scripts/check_platform_ready.py

# Check specific service logs if needed
docker compose logs airflow-worker | grep -i error
```

**🔴 If Platform Shows "Not Ready":**
```bash
# Check service status manually
docker compose ps

# Common issues and solutions:
# 1. Port conflicts - check Prerequisites section
# 2. Insufficient memory - ensure 8GB+ RAM available  
# 3. First-time startup - LLM packages need time to install
# 4. Permission issues - check Docker permissions
# 5. Network issues - Docker image downloads may fail

# View detailed logs
docker compose logs --tail=50
```

**🔴 If Docker Compose Startup Fails:**
```bash
# If you see download failures or network errors during 'docker compose up -d'

# Option 1: Retry with simpler approach (recommended)
docker compose down  # Clean up any partial state
docker compose up -d --no-deps postgres redis rabbitmq  # Start core services first
sleep 30  # Wait for databases to be ready
docker compose up -d  # Start remaining services

# Option 2: Force fresh start without pre-pulling
docker compose down
docker compose up -d --build --force-recreate

# Option 3: Fast startup without LLM packages (recommended for testing)
# Use minimal configuration for faster startup
docker compose -f docker-compose.minimal.yml up -d
# Then install LLM packages after services are running:
sleep 60  # Wait for services to start
docker exec ai-automation-platform-airflow-worker-1 pip install langchain-openai langchain-community
docker exec ai-automation-platform-airflow-scheduler-1 pip install langchain-openai langchain-community
```

**⚡ Quick Recovery Commands:**
```bash
# If containers are stuck or failing
docker compose down --volumes  # Nuclear option - removes all data
docker system prune -f        # Clean up Docker resources
docker compose up -d          # Fresh start

# Check available disk space and memory
df -h                          # Disk space
free -h                        # Memory
docker system df               # Docker space usage
```

---

## 🌐 Access Points & Verification

### Step 4: Verify Platform is Ready

**🎯 Quick Status Check:**
```bash
# Use the automated readiness checker (recommended)
python3 scripts/check_platform_ready.py

# This single command checks:
# • All services health
# • Web interface accessibility  
# • DAG loading status
# • LLM integration readiness
# • Event system functionality
# • End-to-end workflow test
```

**Manual Verification (if needed):**
```bash
# 1. Check Airflow Web UI
curl -f http://localhost:8081/health || echo "Airflow not ready yet"
# Open: http://localhost:8081 (airflow/airflow)

# 2. Check RabbitMQ Management UI  
curl -f http://localhost:15672 || echo "RabbitMQ not ready yet"
# Open: http://localhost:15672 (admin/admin)

# 3. Verify workflows loaded
curl -u airflow:airflow http://localhost:8081/api/v1/dags | jq '.total_entries'
# Should show: 5 workflows loaded
```

---

## 🔄 Running Workflows

### Step 5: Available Workflows

The platform includes several demonstration workflows:

1. **`simple_bug_fix_testing_workflow`** - Basic event-driven testing pipeline
2. **`simple_user_activation_workflow`** - Basic user registration and activation
3. **`llm_bug_fix_testing_workflow`** - LLM-enhanced intelligent testing (🤖 AI-powered)
4. **`bug_fix_testing_workflow`** - Advanced testing with AI orchestration
5. **`user_activation_workflow`** - Advanced user personalization

### Step 6: Running Your First Workflow

**Option A: Use Web Interface**

1. Open Airflow UI: http://localhost:8081
2. Login with `airflow` / `airflow`
3. Find workflow in DAG list (e.g., `simple_bug_fix_testing_workflow`)
4. Click the "Play" button to trigger
5. Monitor execution in the Grid view

**Option B: Use Command Line**

```bash
# Trigger simple bug fix workflow
curl -X POST -u airflow:airflow \
  "http://localhost:8081/api/v1/dags/simple_bug_fix_testing_workflow/dagRuns" \
  -H "Content-Type: application/json" \
  -d "{\"dag_run_id\": \"manual_test_$(date +%s)\"}"

# Check workflow status
curl -u airflow:airflow \
  "http://localhost:8081/api/v1/dags/simple_bug_fix_testing_workflow/dagRuns" | \
  jq '.dag_runs[0].state'
```

**Option C: Use Simulation Scripts**

```bash
# Test RabbitMQ connectivity
python3 scripts/test_rabbitmq.py

# Test LLM integration
python3 scripts/test_llm_integration.py

# Run comprehensive test
python3 scripts/simple_test.py
```

### Step 7: Understanding Workflow Execution

**Workflow States**:
- **queued**: Workflow is waiting to start
- **running**: Workflow is executing
- **success**: All tasks completed successfully
- **failed**: One or more tasks failed

**Monitoring Workflow Progress**:

1. **Via Web UI**:
   - Go to Airflow UI → Grid view
   - Click on task boxes to see logs
   - Green = Success, Red = Failed, Yellow = Running

2. **Via Command Line**:
```bash
# Check specific workflow run
DAG_ID="simple_bug_fix_testing_workflow"
RUN_ID="your_run_id"

curl -u airflow:airflow \
  "http://localhost:8081/api/v1/dags/${DAG_ID}/dagRuns/${RUN_ID}/taskInstances" | \
  jq '.task_instances[] | {task_id: .task_id, state: .state}'
```

3. **Via Logs**:
```bash
# View service logs
docker compose logs -f airflow-worker
docker compose logs -f airflow-scheduler
```

---

## 🤖 LLM-Enhanced Workflows

### Step 8: Running LLM-Powered Workflows

**Prerequisites for Full LLM Features**:
1. Valid OpenAI API key configured in `.env`
2. Internet connectivity for API calls

**Test LLM Availability**:
```bash
# Test LLM integration
python3 scripts/test_llm_integration.py

# Expected output with API key:
# ✅ LLM is available and ready!

# Expected output without API key:
# ⚠️  LLM not available - running in fallback mode
```

**Run LLM-Enhanced Bug Fix Workflow**:
```bash
# Trigger LLM workflow
curl -X POST -u airflow:airflow \
  "http://localhost:8081/api/v1/dags/llm_bug_fix_testing_workflow/dagRuns" \
  -H "Content-Type: application/json" \
  -d "{\"dag_run_id\": \"llm_test_$(date +%s)\"}"

# Monitor LLM workflow
# This workflow demonstrates:
# - AI-powered bug analysis
# - Intelligent test strategy generation
# - Automated result evaluation
# - Comprehensive AI-driven reporting
```

**LLM Workflow Features**:
- **Intelligent Analysis**: AI analyzes code changes and determines optimal testing approach
- **Dynamic Strategy**: AI generates custom test plans based on change complexity
- **Result Evaluation**: AI evaluates test outcomes and recommends deployment decisions
- **Smart Reporting**: AI creates detailed reports with insights and recommendations

---

## 🔍 Troubleshooting Guide

### 🎯 First Step: Use Automated Diagnostics

**Always run the readiness checker first:**
```bash
# This identifies most common issues automatically
python3 scripts/check_platform_ready.py

# The checker will tell you exactly what's wrong and provides:
# ✅ Component-by-component status
# ⚠️  Specific warnings with guidance  
# ❌ Detailed error messages
# 📋 Next steps recommendations
```

### Common Issues & Solutions

**1. Services Won't Start**
```bash
# Problem: Docker containers failing to start
# Solution: Check system resources and ports
docker compose ps
docker compose logs [service-name]

# Free up ports if needed
sudo lsof -ti:5672,8081,15672 | xargs kill -9
```

**2. Workflows Not Loading**
```bash
# Problem: DAGs not appearing in Airflow
# Solution: Check DAG parsing
docker exec ai-automation-platform-airflow-scheduler-1 \
  python /opt/airflow/dags/simple_bug_fix_workflow.py

# Check scheduler logs
docker compose logs airflow-scheduler | grep -i error
```

**3. LLM Not Working**
```bash
# Problem: LLM calls failing
# Solution: Check API key and connectivity
echo $OPENAI_API_KEY  # Should show your API key
python3 scripts/test_llm_integration.py
```

**4. Permission Errors**
```bash
# Problem: Docker permission issues
# Solution: Check Docker permissions
docker run --rm hello-world
# If this fails, check Docker installation and permissions
```

**5. Memory Issues**
```bash
# Problem: Out of memory errors
# Solution: Increase Docker memory allocation
# Go to Docker Desktop → Settings → Resources → Memory
# Increase to at least 8GB
```

**6. Network Issues**
```bash
# Problem: Services can't communicate
# Solution: Check Docker network
docker network ls
docker compose down && docker compose up -d
```

### Getting Help

**Log Collection**:
```bash
# Collect all logs for troubleshooting
mkdir -p troubleshoot_logs
docker compose logs > troubleshoot_logs/all_services.log
docker compose ps > troubleshoot_logs/service_status.log
```

**Service Health Check**:
```bash
# Quick health check script
echo "=== Platform Health Check ==="
echo "Docker status: $(docker --version)"
echo "Compose status: $(docker compose version)"
echo "Services running: $(docker compose ps --format json | jq length)"
echo "Airflow health: $(curl -s http://localhost:8081/health || echo 'NOT READY')"
echo "RabbitMQ health: $(curl -s http://localhost:15672 >/dev/null && echo 'OK' || echo 'NOT READY')"
```

---

## 📊 Monitoring & Operations

### Step 9: Monitoring Platform Health

**Daily Operations Checklist**:

1. **Check Service Health**:
```bash
# All services should show "Up (healthy)"
docker compose ps
```

2. **Monitor Disk Usage**:
```bash
# Check Docker disk usage
docker system df

# Clean up if needed
docker system prune -f
```

3. **Check Workflow Status**:
```bash
# Recent workflow runs
curl -u airflow:airflow \
  "http://localhost:8081/api/v1/dags" | \
  jq '.dags[] | {dag_id: .dag_id, is_paused: .is_paused}'
```

4. **Monitor Resource Usage**:
```bash
# Container resource usage
docker stats --no-stream
```

**Maintenance Operations**:

```bash
# Restart specific service
docker compose restart airflow-scheduler

# Update workflows (after changes)
docker compose restart airflow-scheduler airflow-worker

# Full platform restart
docker compose down && docker compose up -d

# Clean restart (removes data)
docker compose down -v && docker compose up -d
```

---

## 🚀 Production Deployment

### Step 10: Production Considerations

**Security Hardening**:
1. Change default passwords in `.env`
2. Use secrets management for API keys
3. Enable HTTPS for web interfaces
4. Restrict network access

**Scaling**:
1. Add more Airflow workers: `docker compose up -d --scale airflow-worker=3`
2. Configure RabbitMQ clustering
3. Use external PostgreSQL database
4. Add load balancing

**Monitoring & Alerting**:
1. Set up Prometheus metrics collection
2. Configure Grafana dashboards  
3. Add alerting for failed workflows
4. Monitor LLM API usage and costs

**Backup & Recovery**:
1. Backup PostgreSQL database regularly
2. Backup workflow configurations
3. Document recovery procedures
4. Test disaster recovery

---

## 📚 Advanced Usage

### Custom Workflow Development

**Creating New Workflows**:
1. Create new DAG file in `airflow/dags/`
2. Use existing workflows as templates
3. Register with event subscribers for triggers
4. Test in development environment

**Adding LLM Capabilities**:
```python
from services.ai_orchestrator.llm_orchestrator import LLMOrchestrator

# Create custom orchestrator
orchestrator = LLMOrchestrator(
    name="MyOrchestrator",
    description="Custom workflow orchestrator"
)

# Add custom tools
orchestrator.register_tool("my_tool", my_function, "Tool description")

# Use in workflow
result = orchestrator.orchestrate_workflow(context, "Your goal here")
```

**Event-Driven Architecture**:
```python
from services.publishers.event_publisher import WorkflowEventPublisher
from services.subscribers.event_subscriber import WorkflowEventSubscriber

# Publish events
publisher = WorkflowEventPublisher()
publisher.publish_event('my.custom.event', data)

# Subscribe to events  
subscriber = WorkflowEventSubscriber()
message = subscriber.check_for_message('my_queue')
```

---

## 🎯 Quick Reference

### Essential Commands

```bash
# Platform Management
docker compose up -d          # Start platform
docker compose down          # Stop platform  
docker compose ps           # Check status
docker compose logs [service] # View logs

# Workflow Management
curl -u airflow:airflow http://localhost:8081/api/v1/dags  # List workflows
# Trigger workflow via API (see examples above)

# Monitoring
docker stats                 # Resource usage
docker compose logs -f       # Follow logs
```

### Access Points
- **Airflow UI**: http://localhost:8081 (airflow/airflow)
- **RabbitMQ Management**: http://localhost:15672 (admin/admin)
- **API Documentation**: http://localhost:8081/api/v1/ui/

### Important File Locations
- **Workflows**: `airflow/dags/`
- **Configuration**: `.env`
- **Logs**: `airflow/logs/`
- **Services**: `services/`

---

## ✅ Success Checklist

After following this guide, you should have:

- [ ] ✅ All Docker services running and healthy
- [ ] ✅ Airflow UI accessible with workflows loaded
- [ ] ✅ RabbitMQ management UI accessible
- [ ] ✅ Successfully triggered and completed a workflow
- [ ] ✅ LLM integration tested (with or without API key)
- [ ] ✅ Understanding of monitoring and troubleshooting
- [ ] ✅ Platform ready for development or production use

**🎉 Congratulations! Your AI Automation Platform is now fully operational!**

---

**Need Help?**
- Check troubleshooting section above
- Review log files for specific error messages
- Ensure all prerequisites are met
- Verify configuration settings in `.env`