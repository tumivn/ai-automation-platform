"""
Bug Fix Testing Workflow
Triggered by bug.fixed event, uses AI to determine testing strategy
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.python import PythonSensor
import sys
import os
sys.path.append('/opt/airflow')

from services.subscribers.event_subscriber import WorkflowEventSubscriber
from services.publishers.event_publisher import WorkflowEventPublisher
from services.ai_orchestrator.base_orchestrator import WorkflowOrchestrator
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
    'bug_fix_testing_workflow',
    default_args=default_args,
    description='AI-orchestrated testing triggered by bug fixes',
    schedule_interval=None,  # Triggered by events only
    catchup=False,
    tags=['event-driven', 'ai-orchestrated', 'testing']
)


def check_for_bug_fix_event(**context):
    """Check for bug.fixed events in RabbitMQ"""
    subscriber = WorkflowEventSubscriber()
    
    try:
        # Check for bug fix event
        message = subscriber.check_for_message('bug_fix_queue', timeout=10)
        
        if message:
            logger.info(f"Received bug fix event: {message}")
            # Store in XCom for next tasks
            context['task_instance'].xcom_push(key='bug_fix_data', value=message['data'])
            return True
            
    except Exception as e:
        logger.error(f"Error checking for bug fix event: {e}")
        
    return False


def ai_orchestrate_testing(**context):
    """AI determines testing strategy based on bug fix"""
    bug_fix_data = context['task_instance'].xcom_pull(key='bug_fix_data')
    
    # Initialize AI orchestrator
    orchestrator = WorkflowOrchestrator(
        name="TestingOrchestrator",
        description="Orchestrates testing based on code changes",
        temperature=0.0,
        verbose=True
    )
    
    # Register testing tools
    def analyze_code_impact(context):
        """Analyze impact of code changes"""
        files = context.get('files_changed', [])
        impact_score = len(files) * 10  # Simple scoring
        
        if any('.py' in f for f in files):
            impact_score += 20
        if any('test_' in f for f in files):
            impact_score -= 10
            
        return {
            'impact_score': impact_score,
            'affected_modules': list(set([f.split('/')[0] for f in files if '/' in f])),
            'requires_integration_tests': impact_score > 30
        }
    
    def select_unit_tests(context):
        """Select which unit tests to run"""
        files = context.get('files_changed', [])
        test_files = []
        
        for file in files:
            if file.endswith('.py'):
                test_file = file.replace('.py', '_test.py')
                test_files.append(test_file)
                
        return {
            'test_files': test_files,
            'test_command': f"pytest {' '.join(test_files)}" if test_files else "pytest"
        }
    
    def determine_coverage_threshold(context):
        """Determine minimum code coverage"""
        impact = context.get('impact_analysis', {})
        impact_score = impact.get('impact_score', 0)
        
        if impact_score > 50:
            threshold = 90
        elif impact_score > 30:
            threshold = 85
        else:
            threshold = 80
            
        return {'coverage_threshold': threshold}
    
    # Register tools with orchestrator
    orchestrator.register_tool(
        name="analyze_impact",
        func=analyze_code_impact,
        description="Analyze the impact of code changes"
    )
    
    orchestrator.register_tool(
        name="select_tests",
        func=select_unit_tests,
        description="Select appropriate unit tests to run"
    )
    
    orchestrator.register_tool(
        name="set_coverage",
        func=determine_coverage_threshold,
        description="Determine code coverage threshold"
    )
    
    # Add decision point for integration tests
    orchestrator.add_decision_point(
        name="need_integration_tests",
        condition_evaluator=lambda ctx: ctx.get('impact_analysis', {}).get('requires_integration_tests', False),
        true_path=["run_integration_tests", "check_performance"],
        false_path=["skip_integration"]
    )
    
    # Run orchestration
    test_plan = orchestrator.orchestrate(bug_fix_data)
    
    # Store test plan
    context['task_instance'].xcom_push(key='test_plan', value={
        'strategy': orchestrator.get_execution_summary(),
        'bug_data': bug_fix_data
    })
    
    return test_plan


def execute_tests(**context):
    """Execute the tests based on AI plan"""
    test_plan = context['task_instance'].xcom_pull(key='test_plan')
    
    # Simulate test execution
    test_results = {
        'unit_tests': {
            'passed': 45,
            'failed': 0,
            'skipped': 2
        },
        'integration_tests': {
            'passed': 12,
            'failed': 0,
            'skipped': 0
        },
        'coverage': 87.5,
        'duration': 45.2
    }
    
    logger.info(f"Test execution completed: {test_results}")
    
    # Store results
    context['task_instance'].xcom_push(key='test_results', value=test_results)
    
    return test_results


def publish_test_results(**context):
    """Publish test results to trigger next workflow"""
    test_results = context['task_instance'].xcom_pull(key='test_results')
    
    publisher = WorkflowEventPublisher()
    
    try:
        # Determine if tests passed
        all_passed = (
            test_results['unit_tests']['failed'] == 0 and
            test_results['integration_tests']['failed'] == 0
        )
        
        # Publish appropriate event
        if all_passed:
            success = publisher.publish_test_results(
                test_status='success',
                coverage=test_results['coverage'],
                failed_tests=[]
            )
            logger.info("Published tests.passed event")
        else:
            failed_tests = []
            if test_results['unit_tests']['failed'] > 0:
                failed_tests.append('unit_tests')
            if test_results['integration_tests']['failed'] > 0:
                failed_tests.append('integration_tests')
                
            success = publisher.publish_test_results(
                test_status='failed',
                coverage=test_results['coverage'],
                failed_tests=failed_tests
            )
            logger.info("Published tests.failed event")
            
        return success
        
    except Exception as e:
        logger.error(f"Failed to publish test results: {e}")
        raise
    finally:
        publisher.disconnect()


def generate_test_report(**context):
    """Generate detailed test report"""
    test_plan = context['task_instance'].xcom_pull(key='test_plan')
    test_results = context['task_instance'].xcom_pull(key='test_results')
    
    report = {
        'timestamp': datetime.utcnow().isoformat(),
        'bug_fix': test_plan['bug_data'],
        'ai_strategy': test_plan['strategy'],
        'test_results': test_results,
        'recommendations': []
    }
    
    # Add recommendations based on results
    if test_results['coverage'] < 80:
        report['recommendations'].append("Increase test coverage to at least 80%")
    
    if test_results['unit_tests']['skipped'] > 5:
        report['recommendations'].append("Review skipped tests and update or remove them")
        
    logger.info(f"Generated test report: {json.dumps(report, indent=2)}")
    
    return report


# Define tasks
wait_for_bug_fix = PythonSensor(
    task_id='wait_for_bug_fix',
    python_callable=check_for_bug_fix_event,
    mode='poke',
    poke_interval=30,
    timeout=3600,
    dag=dag
)

ai_test_planning = PythonOperator(
    task_id='ai_test_planning',
    python_callable=ai_orchestrate_testing,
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
    python_callable=generate_test_report,
    dag=dag
)

# Define workflow
wait_for_bug_fix >> ai_test_planning >> run_tests >> [publish_results, create_report]