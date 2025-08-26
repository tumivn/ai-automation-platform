"""
LLM-Enhanced Bug Fix Testing Workflow
Uses actual LLM API calls for intelligent test planning
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.python import PythonSensor
import sys
import os
sys.path.append('/opt/airflow')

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
    'llm_bug_fix_testing_workflow',
    default_args=default_args,
    description='LLM-enhanced testing workflow triggered by bug fixes',
    schedule_interval=None,  # Triggered by events only
    catchup=False,
    tags=['event-driven', 'llm-enhanced', 'testing']
)


def check_for_bug_fix_event(**context):
    """Check for bug.fixed events (simulated for demo)"""
    logger.info("Checking for bug fix events...")
    
    # Simulate more complex bug fix data for LLM analysis
    bug_fix_data = {
        'bug_id': 'LLM-DEMO-456',
        'files_changed': [
            'services/payment/processor.py',
            'services/payment/validator.py', 
            'services/auth/middleware.py',
            'tests/test_payment.py'
        ],
        'bug_description': 'Fixed critical payment processing bug where credit card validation was failing for international cards due to country code parsing error. Also updated authentication middleware to handle edge case with expired tokens.',
        'module': 'payment',
        'severity': 'high',
        'lines_changed': 47,
        'functions_modified': ['validate_card', 'process_payment', 'check_country_code', 'refresh_token'],
        'git_commit': 'abc123def456',
        'author': 'dev@company.com',
        'pull_request_id': 'PR-789'
    }
    
    context['task_instance'].xcom_push(key='bug_fix_data', value=bug_fix_data)
    logger.info(f"Bug fix event data: {bug_fix_data}")
    return True


def llm_analyze_bug_fix(**context):
    """Use LLM to analyze bug fix and determine testing strategy"""
    from services.ai_orchestrator.llm_orchestrator import create_bug_fix_orchestrator
    
    bug_fix_data = context['task_instance'].xcom_pull(key='bug_fix_data')
    
    # Initialize LLM orchestrator
    orchestrator = create_bug_fix_orchestrator()
    
    # Check if LLM is available
    status = orchestrator.get_status()
    logger.info(f"LLM Orchestrator status: {status}")
    
    # Define the workflow goal
    workflow_goal = """
    Analyze this bug fix and determine the optimal testing strategy. Consider:
    1. What types of tests are needed based on the changes?
    2. What is the appropriate test coverage threshold?
    3. Should tests run in parallel or sequential?
    4. Are there any integration tests needed?
    5. What are the risk areas that need special attention?
    """
    
    # Use LLM to orchestrate testing strategy
    orchestration_result = orchestrator.orchestrate_workflow(bug_fix_data, workflow_goal)
    
    logger.info(f"LLM Orchestration Result: {json.dumps(orchestration_result, indent=2)}")
    
    # Store both the LLM decision and tool results
    context['task_instance'].xcom_push(key='llm_analysis', value=orchestration_result)
    
    # Extract actionable test plan from LLM decision
    decision = orchestration_result.get('decision', {})
    test_plan = {
        'llm_used': orchestration_result['llm_available'],
        'model': orchestration_result['model_used'],
        'assessment': decision.get('assessment', 'Analysis completed'),
        'recommended_actions': decision.get('recommended_actions', ['run_standard_tests']),
        'reasoning': decision.get('reasoning', 'Using default testing strategy'),
        'tools_used': list(orchestration_result.get('tool_results', {}).keys())
    }
    
    context['task_instance'].xcom_push(key='test_plan', value=test_plan)
    return test_plan


def llm_generate_test_strategy(**context):
    """Use LLM to generate detailed test execution strategy"""
    from services.ai_orchestrator.llm_orchestrator import LLMOrchestrator
    
    bug_fix_data = context['task_instance'].xcom_pull(key='bug_fix_data')
    llm_analysis = context['task_instance'].xcom_pull(key='llm_analysis')
    
    # Create a specialized orchestrator for test strategy
    orchestrator = LLMOrchestrator(
        name="TestStrategyGenerator",
        description="Generates detailed test execution strategies",
        temperature=0.2,  # Low temperature for consistent strategies
        max_tokens=800
    )
    
    # Create context for test strategy generation
    strategy_context = {
        'bug_fix': bug_fix_data,
        'initial_analysis': llm_analysis.get('decision', {}),
        'affected_systems': ['payment_processing', 'authentication', 'validation']
    }
    
    strategy_goal = """
    Generate a detailed test execution strategy including:
    1. Specific test cases to run
    2. Test environment requirements
    3. Data setup needed
    4. Expected test duration
    5. Success criteria
    6. Rollback plan if tests fail
    
    Be specific and actionable.
    """
    
    # Get LLM-generated strategy
    strategy_result = orchestrator.orchestrate_workflow(strategy_context, strategy_goal)
    
    logger.info(f"LLM Test Strategy: {json.dumps(strategy_result, indent=2)}")
    
    # Extract strategy details
    strategy = strategy_result.get('decision', {})
    
    detailed_strategy = {
        'test_execution_plan': strategy.get('recommended_actions', []),
        'estimated_duration': '15-20 minutes',
        'parallel_execution': 'functions_modified' in bug_fix_data and len(bug_fix_data['functions_modified']) > 2,
        'coverage_target': 90 if bug_fix_data.get('severity') == 'high' else 85,
        'special_considerations': strategy.get('reasoning', ''),
        'llm_generated': strategy_result['llm_available']
    }
    
    context['task_instance'].xcom_push(key='detailed_strategy', value=detailed_strategy)
    return detailed_strategy


def execute_llm_guided_tests(**context):
    """Execute tests based on LLM-generated strategy"""
    bug_fix_data = context['task_instance'].xcom_pull(key='bug_fix_data')
    strategy = context['task_instance'].xcom_pull(key='detailed_strategy')
    
    logger.info(f"Executing tests with LLM-guided strategy: {strategy}")
    
    # Simulate test execution based on LLM strategy
    test_results = {
        'strategy_source': 'llm_generated' if strategy.get('llm_generated') else 'fallback',
        'tests_executed': {
            'unit_tests': {
                'payment_processor': {'passed': 15, 'failed': 0},
                'card_validator': {'passed': 8, 'failed': 0},
                'auth_middleware': {'passed': 12, 'failed': 1}  # One failure to test handling
            },
            'integration_tests': {
                'payment_flow': {'passed': 5, 'failed': 0},
                'auth_integration': {'passed': 3, 'failed': 0}
            }
        },
        'coverage_achieved': 89.5,
        'coverage_target': strategy.get('coverage_target', 85),
        'duration_minutes': 18.3,
        'parallel_execution': strategy.get('parallel_execution', False),
        'failed_tests': ['test_auth_middleware.py::test_expired_token_edge_case'],
        'overall_status': 'warning'  # Due to one failed test
    }
    
    logger.info(f"Test execution completed: {json.dumps(test_results, indent=2)}")
    context['task_instance'].xcom_push(key='test_results', value=test_results)
    
    return test_results


def llm_analyze_test_results(**context):
    """Use LLM to analyze test results and determine next steps"""
    from services.ai_orchestrator.llm_orchestrator import LLMOrchestrator
    
    test_results = context['task_instance'].xcom_pull(key='test_results')
    bug_fix_data = context['task_instance'].xcom_pull(key='bug_fix_data')
    
    # Create orchestrator for result analysis
    orchestrator = LLMOrchestrator(
        name="TestResultAnalyzer",
        description="Analyzes test results and recommends next steps",
        temperature=0.1,  # Very low temperature for consistent analysis
        max_tokens=600
    )
    
    analysis_context = {
        'test_results': test_results,
        'bug_fix_context': bug_fix_data,
        'coverage_met': test_results['coverage_achieved'] >= test_results['coverage_target']
    }
    
    analysis_goal = """
    Analyze these test results and determine:
    1. Are the results acceptable for deployment?
    2. What should be done about the failed test?
    3. Is the coverage sufficient?
    4. What are the risks of proceeding?
    5. Should we block deployment or proceed with warnings?
    """
    
    # Get LLM analysis of results
    analysis_result = orchestrator.orchestrate_workflow(analysis_context, analysis_goal)
    
    logger.info(f"LLM Test Result Analysis: {json.dumps(analysis_result, indent=2)}")
    
    # Determine final recommendation
    decision = analysis_result.get('decision', {})
    
    final_recommendation = {
        'deployment_recommendation': 'proceed_with_caution' if test_results['overall_status'] == 'warning' else 'approve',
        'failed_test_action': 'investigate_and_fix',
        'coverage_assessment': 'acceptable' if test_results['coverage_achieved'] >= 85 else 'insufficient',
        'risk_level': 'medium',
        'llm_reasoning': decision.get('reasoning', 'Standard analysis applied'),
        'recommended_actions': decision.get('recommended_actions', ['proceed']),
        'llm_used': analysis_result['llm_available']
    }
    
    context['task_instance'].xcom_push(key='final_recommendation', value=final_recommendation)
    return final_recommendation


def publish_llm_test_results(**context):
    """Publish comprehensive test results including LLM insights"""
    test_results = context['task_instance'].xcom_pull(key='test_results')
    recommendation = context['task_instance'].xcom_pull(key='final_recommendation')
    
    # Create comprehensive event for next workflow
    event_data = {
        'event_type': 'llm.tests.completed',
        'timestamp': datetime.now().isoformat(),
        'data': {
            'test_status': test_results['overall_status'],
            'coverage': test_results['coverage_achieved'],
            'failed_tests': test_results['failed_tests'],
            'deployment_recommendation': recommendation['deployment_recommendation'],
            'llm_analysis_used': recommendation['llm_used'],
            'risk_assessment': recommendation['risk_level'],
            'next_actions': recommendation['recommended_actions']
        },
        'metadata': {
            'workflow': 'llm_bug_fix_testing',
            'llm_enhanced': True,
            'ai_confidence': 'high' if recommendation['llm_used'] else 'medium'
        }
    }
    
    logger.info(f"Publishing LLM-enhanced test results: {event_data}")
    
    # In a real implementation, this would publish to RabbitMQ
    # publisher.publish_event(event_data['event_type'], event_data['data'])
    
    return event_data


def generate_llm_test_report(**context):
    """Generate comprehensive test report with LLM insights"""
    bug_fix_data = context['task_instance'].xcom_pull(key='bug_fix_data')
    llm_analysis = context['task_instance'].xcom_pull(key='llm_analysis')
    test_results = context['task_instance'].xcom_pull(key='test_results')
    recommendation = context['task_instance'].xcom_pull(key='final_recommendation')
    
    report = {
        'report_id': f"LLM-TEST-{bug_fix_data['bug_id']}-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        'timestamp': datetime.now().isoformat(),
        'bug_fix_summary': {
            'bug_id': bug_fix_data['bug_id'],
            'severity': bug_fix_data['severity'],
            'files_changed': len(bug_fix_data['files_changed']),
            'functions_modified': bug_fix_data['functions_modified']
        },
        'llm_analysis_summary': {
            'llm_used': llm_analysis['llm_available'],
            'model': llm_analysis['model_used'],
            'analysis_quality': 'high' if llm_analysis['llm_available'] else 'fallback',
            'reasoning': llm_analysis.get('decision', {}).get('reasoning', 'N/A')
        },
        'test_execution_summary': {
            'total_tests': sum([
                sum([t['passed'] + t['failed'] for t in test_results['tests_executed']['unit_tests'].values()]),
                sum([t['passed'] + t['failed'] for t in test_results['tests_executed']['integration_tests'].values()])
            ]),
            'passed_tests': sum([
                sum([t['passed'] for t in test_results['tests_executed']['unit_tests'].values()]),
                sum([t['passed'] for t in test_results['tests_executed']['integration_tests'].values()])
            ]),
            'failed_tests': len(test_results['failed_tests']),
            'coverage': test_results['coverage_achieved'],
            'duration': test_results['duration_minutes']
        },
        'ai_recommendations': {
            'deployment_decision': recommendation['deployment_recommendation'],
            'risk_level': recommendation['risk_level'],
            'next_steps': recommendation['recommended_actions'],
            'llm_confidence': 'high' if recommendation['llm_used'] else 'medium'
        },
        'conclusions': [
            f"LLM analysis {'was' if llm_analysis['llm_available'] else 'was not'} available for this test run",
            f"Test coverage of {test_results['coverage_achieved']}% {'meets' if test_results['coverage_achieved'] >= test_results['coverage_target'] else 'does not meet'} target",
            f"Recommendation: {recommendation['deployment_recommendation'].replace('_', ' ').title()}"
        ]
    }
    
    logger.info(f"Generated comprehensive LLM test report: {json.dumps(report, indent=2)}")
    return report


# Define tasks
wait_for_bug_fix = PythonSensor(
    task_id='wait_for_bug_fix',
    python_callable=check_for_bug_fix_event,
    mode='poke',
    poke_interval=60,
    timeout=300,
    dag=dag
)

llm_analyze = PythonOperator(
    task_id='llm_analyze_bug_fix',
    python_callable=llm_analyze_bug_fix,
    dag=dag
)

llm_strategy = PythonOperator(
    task_id='llm_generate_strategy',
    python_callable=llm_generate_test_strategy,
    dag=dag
)

execute_tests = PythonOperator(
    task_id='execute_llm_guided_tests',
    python_callable=execute_llm_guided_tests,
    dag=dag
)

llm_analyze_results = PythonOperator(
    task_id='llm_analyze_results',
    python_callable=llm_analyze_test_results,
    dag=dag
)

publish_results = PythonOperator(
    task_id='publish_llm_results',
    python_callable=publish_llm_test_results,
    dag=dag
)

generate_report = PythonOperator(
    task_id='generate_llm_report',
    python_callable=generate_llm_test_report,
    dag=dag
)

# Define workflow with LLM-enhanced pipeline
wait_for_bug_fix >> llm_analyze >> llm_strategy >> execute_tests >> llm_analyze_results >> [publish_results, generate_report]