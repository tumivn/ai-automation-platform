# AI Automation Platform - Quick Start

## 🚀 One-Command Setup

```bash
# Clone and navigate to directory (if needed)
cd ai-automation-platform

# Start everything with automated verification
./start_platform.sh
```

**That's it!** The script will:
- ✅ Verify prerequisites 
- ✅ Create configuration files if needed
- ✅ Start all services with proper LLM packages
- ✅ Run comprehensive readiness checks
- ✅ Provide clear status and next steps

## 🎯 Expected Result

```
🎉 SUCCESS: Platform is ready for use!

Quick Access Links:
  • Airflow UI: http://localhost:8081 (airflow/airflow)
  • RabbitMQ UI: http://localhost:15672 (admin/admin)

Next Steps:
  1. Open Airflow UI to explore workflows
  2. Check USER_GUIDE.md for detailed usage instructions  
  3. Add OpenAI API key to .env for full LLM features
```

## 🔧 Manual Setup (Alternative)

If you prefer manual control:

```bash
# 1. Start services
docker compose up -d

# 2. Wait for startup (5-8 minutes first time)
sleep 300

# 3. Check readiness
python3 scripts/check_platform_ready.py
```

## 🔍 Verify Everything Works

```bash
# Test a workflow
curl -X POST -u airflow:airflow \
  "http://localhost:8081/api/v1/dags/simple_bug_fix_testing_workflow/dagRuns" \
  -H "Content-Type: application/json" \
  -d '{"dag_run_id": "quick_test"}'
```

## 🔧 Common Issues & Quick Fixes

**If startup fails with network/download errors:**
```bash
# Clean restart approach
docker compose down
docker compose up -d postgres redis rabbitmq  # Start core services first
sleep 30
docker compose up -d                           # Start remaining services
```

**If services won't start:**
```bash
# Check resources
docker system df    # Disk space
free -h            # Memory
docker compose ps   # Service status

# Nuclear option (removes all data)
docker compose down --volumes
docker system prune -f
docker compose up -d
```

**If readiness checker shows issues:**
```bash
# Wait longer for first-time startup
sleep 120
python3 scripts/check_platform_ready.py

# Install LLM packages manually if needed
docker exec ai-automation-platform-airflow-worker-1 pip install langchain-openai langchain-community
```

## 🤖 Enable Full LLM Capabilities

1. Get OpenAI API key from https://platform.openai.com
2. Edit `.env` file:
   ```bash
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```
3. Restart: `docker compose restart`
4. Verify: `python3 scripts/check_platform_ready.py`

## 📚 Documentation

- **Complete Setup Guide**: [USER_GUIDE.md](USER_GUIDE.md)
- **Architecture Details**: [AI_AUTOMATION_PLATFORM_REQUIREMENTS.md](AI_AUTOMATION_PLATFORM_REQUIREMENTS.md)  
- **LLM Integration**: [LLM_INTEGRATION_RESULTS.md](LLM_INTEGRATION_RESULTS.md)

## 🛑 Stop Platform

```bash
docker compose down
```

---

**Need Help?** Run `python3 scripts/check_platform_ready.py` for automated diagnostics!