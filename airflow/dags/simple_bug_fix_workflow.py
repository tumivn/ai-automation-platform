"""
Simple Bug Fix Testing Workflow (No AI dependencies)
Triggered by bug.fixed event, demonstrates basic pub/sub workflow
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.python import PythonSensor
import json
import logging

logger = logging.getLogger(__name__)

# Default arguments for the DAG
default_args = {
    'owner': 'ai-platform',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5)
}

# Create DAG
dag = DAG(
    'simple_bug_fix_testing_workflow',
    default_args=default_args,
    description='Simple testing workflow triggered by bug fixes',
    schedule_interval=None,  # Triggered by events only
    catchup=False,
    tags=['event-driven', 'testing', 'simple']
)


def check_for_bug_fix_event(**context):
    """Simulate checking for bug.fixed events"""
    # For demo purposes, return True to allow workflow to proceed
    # In real implementation, this would check RabbitMQ
    logger.info("Checking for bug fix events...")
    
    # Simulate bug fix data
    bug_fix_data = {
        'bug_id': 'DEMO-123',
        'files_changed': ['services/payment.py', 'tests/test_payment.py'],
        'bug_description': 'Demo bug fix for testing',
        'module': 'payment'
    }
    
    context['task_instance'].xcom_push(key='bug_fix_data', value=bug_fix_data)
    logger.info(f"Simulated bug fix event: {bug_fix_data}")
    return True


def analyze_code_changes(**context):
    """Analyze the code changes (simplified version)"""
    bug_fix_data = context['task_instance'].xcom_pull(key='bug_fix_data')
    
    # Simple analysis logic
    files = bug_fix_data.get('files_changed', [])
    analysis = {
        'impact_score': len(files) * 10,
        'test_files_needed': [f.replace('.py', '_test.py') for f in files if f.endswith('.py')],
        'requires_integration_tests': len(files) > 2
    }
    
    logger.info(f"Code analysis completed: {analysis}")
    context['task_instance'].xcom_push(key='analysis', value=analysis)
    return analysis


def select_tests(**context):
    """Select which tests to run based on analysis"""
    analysis = context['task_instance'].xcom_pull(key='analysis')
    bug_data = context['task_instance'].xcom_pull(key='bug_fix_data')
    
    test_plan = {
        'unit_tests': analysis.get('test_files_needed', []),
        'integration_tests': ['integration/test_payment_flow.py'] if analysis.get('requires_integration_tests') else [],
        'coverage_threshold': 85 if analysis.get('impact_score', 0) > 30 else 80
    }
    
    logger.info(f"Test plan created: {test_plan}")
    context['task_instance'].xcom_push(key='test_plan', value=test_plan)
    return test_plan


def execute_tests(**context):
    """Execute the selected tests (simulated)"""
    test_plan = context['task_instance'].xcom_pull(key='test_plan')
    
    # Simulate test execution
    test_results = {
        'unit_tests': {
            'total': len(test_plan.get('unit_tests', [])),
            'passed': len(test_plan.get('unit_tests', [])),
            'failed': 0
        },
        'integration_tests': {
            'total': len(test_plan.get('integration_tests', [])),
            'passed': len(test_plan.get('integration_tests', [])),
            'failed': 0
        },
        'coverage': 87.5,
        'duration': 45.2,
        'status': 'success'
    }
    
    logger.info(f"Test execution completed: {test_results}")
    context['task_instance'].xcom_push(key='test_results', value=test_results)
    return test_results


def publish_test_results(**context):
    """Publish test results (simulated message publishing)"""
    test_results = context['task_instance'].xcom_pull(key='test_results')
    
    # Simulate publishing to RabbitMQ
    event_data = {
        'event_type': 'tests.passed' if test_results['status'] == 'success' else 'tests.failed',
        'timestamp': datetime.now().isoformat(),
        'data': test_results,
        'metadata': {'source': 'simple_bug_fix_workflow'}
    }
    
    logger.info(f"Would publish event: {event_data}")
    
    # In real implementation, this would publish to RabbitMQ
    # publisher.publish_event(event_data['event_type'], event_data['data'])
    
    return event_data


def generate_report(**context):
    """Generate test report"""
    bug_data = context['task_instance'].xcom_pull(key='bug_fix_data')
    test_results = context['task_instance'].xcom_pull(key='test_results')
    
    report = {
        'bug_id': bug_data['bug_id'],
        'files_changed': bug_data['files_changed'],
        'test_summary': test_results,
        'timestamp': datetime.now().isoformat(),
        'status': 'completed'
    }
    
    logger.info(f"Generated test report: {json.dumps(report, indent=2)}")
    return report


# Define tasks
wait_for_bug_fix = PythonSensor(
    task_id='wait_for_bug_fix',
    python_callable=check_for_bug_fix_event,
    mode='poke',
    poke_interval=60,
    timeout=300,  # 5 minutes timeout
    dag=dag
)

analyze_changes = PythonOperator(
    task_id='analyze_code_changes',
    python_callable=analyze_code_changes,
    dag=dag
)

select_test_strategy = PythonOperator(
    task_id='select_tests',
    python_callable=select_tests,
    dag=dag
)

run_tests = PythonOperator(
    task_id='execute_tests',
    python_callable=execute_tests,
    dag=dag
)

publish_results = PythonOperator(
    task_id='publish_test_results',
    python_callable=publish_test_results,
    dag=dag
)

create_report = PythonOperator(
    task_id='generate_report',
    python_callable=generate_report,
    dag=dag
)

# Define workflow
wait_for_bug_fix >> analyze_changes >> select_test_strategy >> run_tests >> [publish_results, create_report]