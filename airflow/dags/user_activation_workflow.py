"""
User Registration & Activation Workflow
Triggered by user.registered event, uses AI to personalize activation emails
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
import random
import hashlib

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
    'user_activation_workflow',
    default_args=default_args,
    description='AI-personalized user activation triggered by registration',
    schedule_interval=None,  # Event-driven
    catchup=False,
    tags=['event-driven', 'ai-orchestrated', 'user-engagement']
)


def check_for_user_registration(**context):
    """Check for user.registered events"""
    subscriber = WorkflowEventSubscriber()
    
    try:
        # Check for registration event
        message = subscriber.check_for_message('user_registration_queue', timeout=10)
        
        if message:
            logger.info(f"Received user registration: {message}")
            context['task_instance'].xcom_push(key='user_data', value=message['data'])
            return True
            
    except Exception as e:
        logger.error(f"Error checking for registration: {e}")
        
    return False


def ai_personalize_activation(**context):
    """AI personalizes the activation email based on user profile"""
    user_data = context['task_instance'].xcom_pull(key='user_data')
    
    # Initialize AI orchestrator
    orchestrator = WorkflowOrchestrator(
        name="ActivationPersonalizer",
        description="Personalizes user activation based on profile",
        temperature=0.7,  # More creative for personalization
        verbose=True
    )
    
    # Define personalization tools
    def analyze_user_profile(context):
        """Analyze user profile for personalization"""
        user_type = context.get('user_type', 'individual')
        location = context.get('location', 'unknown')
        source = context.get('source', 'organic')
        
        profile_analysis = {
            'segment': 'enterprise' if user_type == 'business' else 'consumer',
            'timezone': get_timezone_from_location(location),
            'acquisition_channel': source,
            'personalization_level': 'high' if user_type == 'enterprise' else 'medium'
        }
        
        return profile_analysis
    
    def select_email_template(context):
        """Select appropriate email template"""
        profile = context.get('profile_analysis', {})
        segment = profile.get('segment', 'consumer')
        
        templates = {
            'enterprise': 'enterprise_welcome_template',
            'consumer': 'standard_welcome_template',
            'developer': 'developer_welcome_template'
        }
        
        return {
            'template_id': templates.get(segment, 'standard_welcome_template'),
            'template_variables': {
                'show_enterprise_features': segment == 'enterprise',
                'show_api_docs': segment == 'developer',
                'show_tutorials': segment == 'consumer'
            }
        }
    
    def generate_personalized_content(context):
        """Generate personalized email content"""
        name = context.get('name', 'User')
        user_type = context.get('user_type', 'individual')
        
        # Simulate AI-generated personalized content
        subjects = {
            'business': f"Welcome {name}! Let's scale your business together",
            'individual': f"Welcome aboard, {name}! Your journey starts here",
            'developer': f"{name}, your API keys are ready!"
        }
        
        messages = {
            'business': "We're excited to help you streamline your operations.",
            'individual': "Discover all the amazing features waiting for you.",
            'developer': "Start building amazing applications with our API."
        }
        
        return {
            'subject': subjects.get(user_type, f"Welcome, {name}!"),
            'greeting': f"Hi {name},",
            'main_message': messages.get(user_type, "Welcome to our platform!"),
            'cta_text': "Activate Your Account",
            'footer_message': "Need help? Our support team is here 24/7."
        }
    
    def determine_send_time(context):
        """Determine optimal send time based on timezone"""
        profile = context.get('profile_analysis', {})
        timezone = profile.get('timezone', 'UTC')
        
        # Simulate optimal send time calculation
        optimal_hours = {
            'business': [9, 10, 14],  # Business hours
            'individual': [18, 19, 20],  # Evening hours
            'developer': [10, 14, 22]  # Mixed hours
        }
        
        segment = profile.get('segment', 'consumer')
        hour = random.choice(optimal_hours.get(segment, [10]))
        
        return {
            'send_immediately': True,  # For demo, send immediately
            'optimal_hour': hour,
            'timezone': timezone
        }
    
    # Register tools
    orchestrator.register_tool(
        name="analyze_profile",
        func=analyze_user_profile,
        description="Analyze user profile for segmentation"
    )
    
    orchestrator.register_tool(
        name="select_template",
        func=select_email_template,
        description="Select appropriate email template"
    )
    
    orchestrator.register_tool(
        name="generate_content",
        func=generate_personalized_content,
        description="Generate personalized email content"
    )
    
    orchestrator.register_tool(
        name="optimize_timing",
        func=determine_send_time,
        description="Determine optimal send time"
    )
    
    # Run orchestration
    personalization_result = orchestrator.orchestrate(user_data)
    
    # Compile activation plan
    activation_plan = {
        'user_data': user_data,
        'personalization': orchestrator.get_execution_summary(),
        'activation_token': generate_activation_token(user_data['user_id'])
    }
    
    context['task_instance'].xcom_push(key='activation_plan', value=activation_plan)
    
    return activation_plan


def send_activation_email(**context):
    """Send the personalized activation email"""
    activation_plan = context['task_instance'].xcom_pull(key='activation_plan')
    user_data = activation_plan['user_data']
    
    # Simulate email sending
    email_payload = {
        'to': user_data['email'],
        'from': 'noreply@ai-platform.com',
        'subject': f"Welcome {user_data['name']}! Activate your account",
        'template': 'activation_email',
        'variables': {
            'name': user_data['name'],
            'activation_link': f"https://platform.com/activate/{activation_plan['activation_token']}",
            'user_type': user_data.get('user_type', 'individual')
        },
        'send_at': datetime.utcnow().isoformat()
    }
    
    logger.info(f"Sending activation email: {email_payload}")
    
    # Store email details
    context['task_instance'].xcom_push(key='email_sent', value={
        'email_id': generate_email_id(),
        'sent_to': user_data['email'],
        'sent_at': datetime.utcnow().isoformat(),
        'status': 'sent'
    })
    
    return True


def publish_activation_sent_event(**context):
    """Publish activation.email.sent event"""
    email_details = context['task_instance'].xcom_pull(key='email_sent')
    user_data = context['task_instance'].xcom_pull(key='user_data')
    
    publisher = WorkflowEventPublisher()
    
    try:
        success = publisher.publish_event(
            event_type='activation.email.sent',
            data={
                'user_id': user_data['user_id'],
                'email': user_data['email'],
                'email_id': email_details['email_id'],
                'sent_at': email_details['sent_at']
            },
            metadata={'workflow': 'user_activation'}
        )
        
        logger.info("Published activation.email.sent event")
        return success
        
    except Exception as e:
        logger.error(f"Failed to publish event: {e}")
        raise
    finally:
        publisher.disconnect()


def schedule_follow_up(**context):
    """Schedule follow-up actions based on user segment"""
    activation_plan = context['task_instance'].xcom_pull(key='activation_plan')
    user_data = activation_plan['user_data']
    
    follow_up_schedule = {
        'user_id': user_data['user_id'],
        'scheduled_actions': []
    }
    
    # Schedule based on user type
    if user_data.get('user_type') == 'business':
        follow_up_schedule['scheduled_actions'] = [
            {'action': 'send_onboarding_guide', 'delay_hours': 24},
            {'action': 'schedule_demo_call', 'delay_hours': 48},
            {'action': 'send_case_studies', 'delay_hours': 72}
        ]
    else:
        follow_up_schedule['scheduled_actions'] = [
            {'action': 'send_tips_email', 'delay_hours': 24},
            {'action': 'send_feature_highlights', 'delay_hours': 72},
            {'action': 'send_community_invite', 'delay_hours': 168}
        ]
    
    logger.info(f"Scheduled follow-up actions: {follow_up_schedule}")
    
    # Publish follow-up schedule event
    publisher = WorkflowEventPublisher()
    try:
        publisher.publish_event(
            event_type='onboarding.scheduled',
            data=follow_up_schedule,
            metadata={'source': 'activation_workflow'}
        )
    finally:
        publisher.disconnect()
    
    return follow_up_schedule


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


def generate_activation_token(user_id):
    """Generate activation token"""
    return hashlib.sha256(f"{user_id}_{datetime.utcnow()}".encode()).hexdigest()[:32]


def generate_email_id():
    """Generate unique email ID"""
    return f"email_{datetime.utcnow().timestamp()}_{random.randint(1000, 9999)}"


# Define tasks
wait_for_registration = PythonSensor(
    task_id='wait_for_user_registration',
    python_callable=check_for_user_registration,
    mode='poke',
    poke_interval=30,
    timeout=3600,
    dag=dag
)

personalize_activation = PythonOperator(
    task_id='ai_personalize_activation',
    python_callable=ai_personalize_activation,
    dag=dag
)

send_email = PythonOperator(
    task_id='send_activation_email',
    python_callable=send_activation_email,
    dag=dag
)

publish_sent_event = PythonOperator(
    task_id='publish_activation_sent',
    python_callable=publish_activation_sent_event,
    dag=dag
)

schedule_onboarding = PythonOperator(
    task_id='schedule_follow_up',
    python_callable=schedule_follow_up,
    dag=dag
)

# Define workflow
wait_for_registration >> personalize_activation >> send_email >> [publish_sent_event, schedule_onboarding]