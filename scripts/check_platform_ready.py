#!/usr/bin/env python3
"""
AI Automation Platform - Comprehensive Readiness Checker

This script verifies that all components are installed, configured, and ready for use.
Run this script after 'docker compose up -d' to ensure everything is operational.
"""

import sys
import os
import time
import json
import requests
import subprocess
from datetime import datetime
from urllib.parse import urlparse

# Colors for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

def print_header(text):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{text.center(60)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.END}")

def print_check(name, status, details=""):
    """Print a check result with color coding"""
    if status == "SUCCESS":
        icon = f"{Colors.GREEN}✅{Colors.END}"
        color = Colors.GREEN
    elif status == "WARNING":
        icon = f"{Colors.YELLOW}⚠️{Colors.END}"
        color = Colors.YELLOW
    elif status == "ERROR":
        icon = f"{Colors.RED}❌{Colors.END}"
        color = Colors.RED
    else:
        icon = f"{Colors.BLUE}ℹ️{Colors.END}"
        color = Colors.BLUE
    
    print(f"{icon} {Colors.BOLD}{name}{Colors.END}: {color}{status}{Colors.END}")
    if details:
        print(f"   {details}")

def run_command(cmd, capture_output=True, timeout=30):
    """Run a shell command safely"""
    try:
        result = subprocess.run(
            cmd, 
            shell=True, 
            capture_output=capture_output, 
            text=True, 
            timeout=timeout
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)

def check_docker_services():
    """Check if all Docker services are running"""
    print_header("Docker Services Status")
    
    success, output, error = run_command("docker compose ps --format json")
    if not success:
        print_check("Docker Compose", "ERROR", f"Cannot check services: {error}")
        print("   💡 Try: 'docker compose up -d' to start services")
        return False
    
    try:
        services = []
        for line in output.strip().split('\n'):
            if line.strip():
                services.append(json.loads(line))
        
        if not services:
            print_check("Docker Services", "ERROR", "No services running")
            print("   💡 Run: 'docker compose up -d' to start the platform")
            return False
            
        required_services = [
            'airflow-webserver', 'airflow-scheduler', 'airflow-worker', 
            'airflow-triggerer', 'postgres', 'redis', 'rabbitmq'
        ]
        
        all_healthy = True
        for service_name in required_services:
            service_found = False
            for service in services:
                if service_name in service.get('Service', ''):
                    status = service.get('State', 'unknown')
                    health = service.get('Health', '')
                    
                    if status == 'running' and (not health or health == 'healthy'):
                        print_check(f"{service_name.title()}", "SUCCESS", f"Status: {status}")
                    elif status == 'running' and health == 'starting':
                        print_check(f"{service_name.title()}", "WARNING", f"Status: {status} ({health})")
                        all_healthy = False
                    else:
                        print_check(f"{service_name.title()}", "ERROR", f"Status: {status}")
                        all_healthy = False
                    service_found = True
                    break
            
            if not service_found:
                print_check(f"{service_name.title()}", "ERROR", "Service not found")
                all_healthy = False
        
        return all_healthy
    except Exception as e:
        print_check("Docker Services", "ERROR", f"Failed to parse service status: {e}")
        return False

def check_web_endpoints():
    """Check if web endpoints are accessible"""
    print_header("Web Endpoints Status")
    
    endpoints = [
        {
            'name': 'Airflow Web UI',
            'url': 'http://localhost:8081/health',
            'expected_status': 200,
            'auth': ('airflow', 'airflow'),
            'access_url': 'http://localhost:8081'
        },
        {
            'name': 'RabbitMQ Management',
            'url': 'http://localhost:15672',
            'expected_status': 200,
            'access_url': 'http://localhost:15672'
        }
    ]
    
    all_accessible = True
    for endpoint in endpoints:
        try:
            auth = endpoint.get('auth')
            response = requests.get(
                endpoint['url'], 
                auth=auth, 
                timeout=10,
                allow_redirects=True
            )
            
            if response.status_code == endpoint['expected_status']:
                print_check(
                    endpoint['name'], 
                    "SUCCESS", 
                    f"Access: {endpoint['access_url']}"
                )
            else:
                print_check(
                    endpoint['name'], 
                    "WARNING", 
                    f"Status: {response.status_code}, Access: {endpoint['access_url']}"
                )
                all_accessible = False
        except requests.exceptions.RequestException as e:
            print_check(
                endpoint['name'], 
                "ERROR", 
                f"Cannot connect: {e}"
            )
            all_accessible = False
    
    return all_accessible

def check_airflow_dags():
    """Check if Airflow DAGs are loaded"""
    print_header("Airflow DAGs Status")
    
    try:
        response = requests.get(
            'http://localhost:8081/api/v1/dags',
            auth=('airflow', 'airflow'),
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            total_dags = data.get('total_entries', 0)
            dags = data.get('dags', [])
            
            expected_dags = [
                'simple_bug_fix_testing_workflow',
                'llm_bug_fix_testing_workflow',
                'simple_user_activation_workflow',
                'bug_fix_testing_workflow',
                'user_activation_workflow'
            ]
            
            print_check("DAGs Loaded", "SUCCESS", f"Total: {total_dags} DAGs")
            
            all_loaded = True
            for expected_dag in expected_dags:
                found = any(dag['dag_id'] == expected_dag for dag in dags)
                if found:
                    dag_info = next((dag for dag in dags if dag['dag_id'] == expected_dag), {})
                    paused = dag_info.get('is_paused', True)
                    status = "PAUSED" if paused else "ACTIVE"
                    print_check(f"  {expected_dag}", "SUCCESS", f"Status: {status}")
                else:
                    print_check(f"  {expected_dag}", "ERROR", "DAG not found")
                    all_loaded = False
            
            return all_loaded
        else:
            print_check("DAGs Check", "ERROR", f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_check("DAGs Check", "ERROR", f"Cannot connect: {e}")
        return False

def check_llm_integration():
    """Check LLM integration status"""
    print_header("LLM Integration Status")
    
    # Check if OpenAI API key is configured in containers (more accurate)
    success, output, error = run_command(
        'docker exec ai-automation-platform-airflow-worker-1 python -c "import os; print(len(os.getenv(\'OPENAI_API_KEY\', \'\')))"',
        timeout=15
    )
    
    if success and output.strip().isdigit() and int(output.strip()) > 10:
        print_check("OpenAI API Key", "SUCCESS", "Configured in containers")
        api_key_configured = True
    else:
        # Fallback to local check
        api_key = os.getenv('OPENAI_API_KEY', '')
        if api_key and api_key != 'your_openai_api_key_here':
            print_check("OpenAI API Key", "SUCCESS", "Configured in environment")
            api_key_configured = True
        else:
            print_check("OpenAI API Key", "WARNING", "Not configured - will use fallback mode")
            api_key_configured = False
    
    # Check LLM packages in containers
    containers = [
        'ai-automation-platform-airflow-scheduler-1',
        'ai-automation-platform-airflow-worker-1'
    ]
    
    packages_installed = True
    for container in containers:
        success, output, error = run_command(
            f'docker exec {container} python -c "import langchain_openai, langchain_community; print(\\"OK\\")"',
            timeout=15
        )
        
        if success and "OK" in output:
            print_check(f"LLM Packages ({container.split('-')[-2]})", "SUCCESS", "All packages installed")
        else:
            print_check(f"LLM Packages ({container.split('-')[-2]})", "ERROR", "Packages missing or container not ready")
            packages_installed = False
    
    # Test LLM orchestrator initialization
    if packages_installed:
        success, output, error = run_command(
            '''docker exec ai-automation-platform-airflow-worker-1 python -c "
import sys
sys.path.append('/opt/airflow')
try:
    from services.ai_orchestrator.llm_orchestrator import LLMOrchestrator
    orchestrator = LLMOrchestrator('TestOrchestrator', 'Test')
    status = orchestrator.get_status()
    print('LLM_AVAILABLE:', status['llm_available'])
    print('TOOLS_REGISTERED:', status['tools_registered'])
except Exception as e:
    print('ERROR:', str(e))
"''',
            timeout=20
        )
        
        if success and "LLM_AVAILABLE" in output:
            llm_available = "True" in output
            if llm_available:
                print_check("LLM Integration", "SUCCESS", "Full LLM capabilities ready")
            else:
                print_check("LLM Integration", "WARNING", "Fallback mode - check API key/quota")
        else:
            print_check("LLM Integration", "ERROR", f"Orchestrator test failed: {error}")
            packages_installed = False
    
    return packages_installed and api_key_configured

def check_event_system():
    """Check event/messaging system"""
    print_header("Event System Status")
    
    # Test RabbitMQ connection
    success, output, error = run_command(
        '''docker exec ai-automation-platform-airflow-worker-1 python -c "
import pika
try:
    connection = pika.BlockingConnection(
        pika.ConnectionParameters('rabbitmq', 5672, '/', 
        pika.PlainCredentials('admin', 'admin'))
    )
    connection.close()
    print('RABBITMQ_OK')
except Exception as e:
    print('RABBITMQ_ERROR:', str(e))
"''',
        timeout=15
    )
    
    if success and "RABBITMQ_OK" in output:
        print_check("RabbitMQ Connection", "SUCCESS", "Event messaging ready")
        rabbitmq_ok = True
    else:
        print_check("RabbitMQ Connection", "ERROR", f"Cannot connect: {error}")
        rabbitmq_ok = False
    
    # Test event publisher/subscriber
    if rabbitmq_ok:
        success, output, error = run_command(
            '''docker exec ai-automation-platform-airflow-worker-1 python -c "
import sys
sys.path.append('/opt/airflow')
try:
    from services.publishers.event_publisher import WorkflowEventPublisher
    from services.subscribers.event_subscriber import WorkflowEventSubscriber
    print('EVENT_CLASSES_OK')
except Exception as e:
    print('EVENT_ERROR:', str(e))
"''',
            timeout=10
        )
        
        if success and "EVENT_CLASSES_OK" in output:
            print_check("Event Classes", "SUCCESS", "Publisher/Subscriber ready")
            return True
        else:
            print_check("Event Classes", "ERROR", f"Import failed: {error}")
            return False
    
    return rabbitmq_ok

def run_quick_workflow_test():
    """Run a quick workflow to test end-to-end functionality"""
    print_header("End-to-End Workflow Test")
    
    try:
        # Trigger a simple workflow
        response = requests.post(
            'http://localhost:8081/api/v1/dags/simple_bug_fix_testing_workflow/dagRuns',
            auth=('airflow', 'airflow'),
            headers={'Content-Type': 'application/json'},
            json={'dag_run_id': f'readiness_test_{int(time.time())}'},
            timeout=10
        )
        
        if response.status_code in [200, 201]:
            dag_run_data = response.json()
            dag_run_id = dag_run_data['dag_run_id']
            print_check("Workflow Trigger", "SUCCESS", f"Started: {dag_run_id}")
            
            # Wait a bit and check status
            time.sleep(10)
            
            status_response = requests.get(
                f'http://localhost:8081/api/v1/dags/simple_bug_fix_testing_workflow/dagRuns/{dag_run_id}',
                auth=('airflow', 'airflow'),
                timeout=10
            )
            
            if status_response.status_code == 200:
                status_data = status_response.json()
                state = status_data.get('state', 'unknown')
                
                if state == 'success':
                    print_check("Workflow Execution", "SUCCESS", "End-to-end test completed")
                    return True
                elif state in ['running', 'queued']:
                    print_check("Workflow Execution", "SUCCESS", f"Running (state: {state})")
                    return True
                else:
                    print_check("Workflow Execution", "WARNING", f"State: {state}")
                    return False
            else:
                print_check("Workflow Status Check", "ERROR", "Cannot check workflow status")
                return False
        else:
            print_check("Workflow Trigger", "ERROR", f"HTTP {response.status_code}")
            return False
    
    except Exception as e:
        print_check("Workflow Test", "ERROR", f"Test failed: {e}")
        return False

def generate_status_report():
    """Generate and display final status report"""
    print_header("Platform Readiness Report")
    
    checks = [
        ("Docker Services", check_docker_services),
        ("Web Endpoints", check_web_endpoints),
        ("Airflow DAGs", check_airflow_dags),
        ("LLM Integration", check_llm_integration),
        ("Event System", check_event_system),
        ("Workflow Test", run_quick_workflow_test)
    ]
    
    results = {}
    for check_name, check_func in checks:
        print(f"\n{Colors.BLUE}Running {check_name} check...{Colors.END}")
        results[check_name] = check_func()
    
    # Final summary
    print_header("FINAL READINESS STATUS")
    
    all_passed = all(results.values())
    critical_passed = results.get("Docker Services", False) and results.get("Web Endpoints", False)
    
    if all_passed:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 PLATFORM FULLY READY! 🎉{Colors.END}")
        print(f"{Colors.GREEN}All systems operational. You can now:{Colors.END}")
        print(f"{Colors.WHITE}  • Access Airflow UI: http://localhost:8081 (airflow/airflow){Colors.END}")
        print(f"{Colors.WHITE}  • Access RabbitMQ: http://localhost:15672 (admin/admin){Colors.END}")
        print(f"{Colors.WHITE}  • Run workflows via UI or API{Colors.END}")
        print(f"{Colors.WHITE}  • Use full LLM capabilities (if API key configured){Colors.END}")
    elif critical_passed:
        print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  PLATFORM PARTIALLY READY ⚠️{Colors.END}")
        print(f"{Colors.YELLOW}Core systems working, some features may be limited.{Colors.END}")
        print(f"{Colors.WHITE}  • Basic workflows: ✅ Available{Colors.END}")
        print(f"{Colors.WHITE}  • Web interfaces: ✅ Accessible{Colors.END}")
        print(f"{Colors.WHITE}  • Advanced features: ⚠️  Check individual components{Colors.END}")
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ PLATFORM NOT READY ❌{Colors.END}")
        print(f"{Colors.RED}Critical components are not working. Please check:{Colors.END}")
        print(f"{Colors.WHITE}  • Ensure 'docker compose up -d' completed successfully{Colors.END}")
        print(f"{Colors.WHITE}  • Wait for all services to become healthy{Colors.END}")
        print(f"{Colors.WHITE}  • Check Docker resources (memory, ports){Colors.END}")
    
    # Show individual component status
    print(f"\n{Colors.BOLD}Component Status Summary:{Colors.END}")
    for check_name, passed in results.items():
        status_icon = f"{Colors.GREEN}✅{Colors.END}" if passed else f"{Colors.RED}❌{Colors.END}"
        print(f"  {status_icon} {check_name}")
    
    print(f"\n{Colors.CYAN}For troubleshooting help, check USER_GUIDE.md{Colors.END}")
    
    return 0 if all_passed else (1 if critical_passed else 2)

if __name__ == "__main__":
    print(f"{Colors.BOLD}{Colors.MAGENTA}")
    print("🤖 AI Automation Platform - Readiness Checker")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{Colors.END}")
    
    exit_code = generate_status_report()
    sys.exit(exit_code)