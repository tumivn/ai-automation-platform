"""
Simple User Registration & Activation Workflow (No AI dependencies)
Demonstrates basic event-driven user workflow
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.python import PythonSensor
import json
import logging
import hashlib
import random

logger = logging.getLogger(__name__)

# Default arguments
default_args = {
    'owner': 'ai-platform',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=2)
}

# Create DAG
dag = DAG(
    'simple_user_activation_workflow',
    default_args=default_args,
    description='Simple user activation workflow',
    schedule_interval=None,  # Event-driven
    catchup=False,
    tags=['event-driven', 'user-engagement', 'simple']
)


def check_for_user_registration(**context):
    """Simulate checking for user.registered events"""
    # For demo purposes, simulate user registration data
    user_data = {
        'user_id': 'demo-user-123',
        'email': 'demo@example.com',
        'name': 'Demo User',
        'user_type': 'individual',
        'location': 'US/California'
    }
    
    logger.info(f"Simulated user registration: {user_data}")
    context['task_instance'].xcom_push(key='user_data', value=user_data)
    return True


def analyze_user_profile(**context):
    """Analyze user profile for personalization"""
    user_data = context['task_instance'].xcom_pull(key='user_data')
    
    # Simple profile analysis
    user_type = user_data.get('user_type', 'individual')
    location = user_data.get('location', 'unknown')
    
    profile_analysis = {
        'segment': 'enterprise' if user_type == 'business' else 'consumer',
        'timezone': get_timezone_from_location(location),
        'personalization_level': 'high' if user_type == 'business' else 'medium',
        'recommended_template': 'business_welcome' if user_type == 'business' else 'standard_welcome'
    }
    
    logger.info(f"Profile analysis: {profile_analysis}")
    context['task_instance'].xcom_push(key='profile_analysis', value=profile_analysis)
    return profile_analysis


def generate_activation_content(**context):
    """Generate personalized activation content"""
    user_data = context['task_instance'].xcom_pull(key='user_data')
    profile = context['task_instance'].xcom_pull(key='profile_analysis')
    
    name = user_data.get('name', 'User')
    segment = profile.get('segment', 'consumer')
    
    # Generate content based on segment
    content = {
        'subject': generate_subject_line(name, segment),
        'greeting': f"Hi {name},",
        'main_message': generate_main_message(segment),
        'cta_text': "Activate Your Account",
        'activation_token': generate_activation_token(user_data['user_id']),
        'template': profile.get('recommended_template')
    }
    
    logger.info(f"Generated activation content for {segment} segment")
    context['task_instance'].xcom_push(key='activation_content', value=content)
    return content


def send_activation_email(**context):
    """Simulate sending activation email"""
    user_data = context['task_instance'].xcom_pull(key='user_data')
    content = context['task_instance'].xcom_pull(key='activation_content')
    
    # Simulate email sending
    email_payload = {
        'to': user_data['email'],
        'from': 'noreply@ai-platform.com',
        'subject': content['subject'],
        'template': content['template'],
        'variables': {
            'name': user_data['name'],
            'greeting': content['greeting'],
            'main_message': content['main_message'],
            'cta_text': content['cta_text'],
            'activation_link': f"https://platform.com/activate/{content['activation_token']}"
        },
        'sent_at': datetime.now().isoformat()
    }
    
    logger.info(f"Simulated email sent to {user_data['email']}")
    context['task_instance'].xcom_push(key='email_sent', value=email_payload)
    return email_payload


def schedule_follow_up(**context):
    """Schedule follow-up actions"""
    user_data = context['task_instance'].xcom_pull(key='user_data')
    profile = context['task_instance'].xcom_pull(key='profile_analysis')
    
    segment = profile.get('segment', 'consumer')
    
    # Schedule based on segment
    if segment == 'enterprise':
        follow_up_actions = [
            {'action': 'send_onboarding_guide', 'delay_hours': 24},
            {'action': 'schedule_demo_call', 'delay_hours': 48},
            {'action': 'send_case_studies', 'delay_hours': 72}
        ]
    else:
        follow_up_actions = [
            {'action': 'send_tips_email', 'delay_hours': 24},
            {'action': 'send_feature_highlights', 'delay_hours': 72},
            {'action': 'send_community_invite', 'delay_hours': 168}
        ]
    
    follow_up_schedule = {
        'user_id': user_data['user_id'],
        'segment': segment,
        'scheduled_actions': follow_up_actions
    }
    
    logger.info(f"Scheduled {len(follow_up_actions)} follow-up actions for {segment} user")
    return follow_up_schedule


def publish_activation_event(**context):
    """Simulate publishing activation.email.sent event"""
    user_data = context['task_instance'].xcom_pull(key='user_data')
    email_details = context['task_instance'].xcom_pull(key='email_sent')
    
    event_data = {
        'event_type': 'activation.email.sent',
        'timestamp': datetime.now().isoformat(),
        'data': {
            'user_id': user_data['user_id'],
            'email': user_data['email'],
            'sent_at': email_details['sent_at']
        },
        'metadata': {'workflow': 'simple_user_activation'}
    }
    
    logger.info(f"Would publish event: {event_data['event_type']}")
    return event_data


# Helper functions
def get_timezone_from_location(location):
    """Get timezone from location (simplified)"""
    timezone_map = {
        'US': 'America/New_York',
        'UK': 'Europe/London',
        'EU': 'Europe/Berlin',
        'Asia': 'Asia/Tokyo'
    }
    
    for key in timezone_map:
        if key in str(location).upper():
            return timezone_map[key]
    
    return 'UTC'


def generate_subject_line(name, segment):
    """Generate subject line based on segment"""
    subjects = {
        'enterprise': f"Welcome {name}! Let's scale your business together",
        'consumer': f"Welcome aboard, {name}! Your journey starts here"
    }
    return subjects.get(segment, f"Welcome, {name}!")


def generate_main_message(segment):
    """Generate main message based on segment"""
    messages = {
        'enterprise': "We're excited to help you streamline your operations and scale your business.",
        'consumer': "Discover all the amazing features waiting for you on our platform."
    }
    return messages.get(segment, "Welcome to our platform!")


def generate_activation_token(user_id):
    """Generate activation token"""
    return hashlib.sha256(f"{user_id}_{datetime.now().timestamp()}".encode()).hexdigest()[:32]


# Define tasks
wait_for_registration = PythonSensor(
    task_id='wait_for_user_registration',
    python_callable=check_for_user_registration,
    mode='poke',
    poke_interval=60,
    timeout=300,  # 5 minutes timeout
    dag=dag
)

analyze_profile = PythonOperator(
    task_id='analyze_user_profile',
    python_callable=analyze_user_profile,
    dag=dag
)

generate_content = PythonOperator(
    task_id='generate_activation_content',
    python_callable=generate_activation_content,
    dag=dag
)

send_email = PythonOperator(
    task_id='send_activation_email',
    python_callable=send_activation_email,
    dag=dag
)

schedule_onboarding = PythonOperator(
    task_id='schedule_follow_up',
    python_callable=schedule_follow_up,
    dag=dag
)

publish_event = PythonOperator(
    task_id='publish_activation_event',
    python_callable=publish_activation_event,
    dag=dag
)

# Define workflow
wait_for_registration >> analyze_profile >> generate_content >> send_email >> [schedule_onboarding, publish_event]