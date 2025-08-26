#!/usr/bin/env python3
"""
Simulate a user registration event to trigger the activation workflow
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.publishers.event_publisher import WorkflowEventPublisher
import argparse
import logging
import random
import uuid

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def simulate_user_registration(user_type='individual'):
    """Simulate a user.registered event"""
    
    publisher = WorkflowEventPublisher(
        host='localhost',  # Use localhost when running outside Docker
        port=5672,
        username='admin',
        password='admin'
    )
    
    try:
        publisher.connect()
        
        # Generate random user data
        user_id = str(uuid.uuid4())
        names = ['Alice Johnson', 'Bob Smith', 'Charlie Brown', 'Diana Prince']
        locations = ['US/California', 'UK/London', 'EU/Berlin', 'Asia/Tokyo']
        
        # Simulate user registration
        success = publisher.publish_user_registered(
            user_id=user_id,
            email=f"user_{user_id[:8]}@example.com",
            name=random.choice(names),
            user_type=user_type,
            location=random.choice(locations)
        )
        
        if success:
            logger.info("✅ User registration event published successfully!")
            logger.info(f"User ID: {user_id}")
            logger.info("Check Airflow UI to see the activation workflow triggered")
        else:
            logger.error("❌ Failed to publish registration event")
            
    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        publisher.disconnect()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate user registration event")
    parser.add_argument(
        '--user-type', 
        choices=['individual', 'business', 'developer'],
        default='individual',
        help='Type of user to register'
    )
    
    args = parser.parse_args()
    
    print(f"👤 Simulating {args.user_type} user registration...")
    simulate_user_registration(args.user_type)
    print("\n📊 Check the following:")
    print("1. Airflow UI: http://localhost:8080")
    print("2. RabbitMQ Management: http://localhost:15672")
    print("3. Look for 'user_activation_workflow' in Airflow")