#!/usr/bin/env python3
"""
Simplified test for the platform
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pika
import json
import uuid
from datetime import datetime

def simple_publish_test():
    """Simple test to publish an event"""
    try:
        # Connect with shorter timeout
        parameters = pika.ConnectionParameters(
            host='localhost',
            port=5672,
            credentials=pika.PlainCredentials('admin', 'admin'),
            connection_attempts=3,
            retry_delay=1,
            socket_timeout=10
        )
        
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()
        
        # Declare exchange
        channel.exchange_declare(
            exchange='business_events',
            exchange_type='topic',
            durable=True
        )
        
        # Publish bug fix event
        bug_fix_message = {
            'event_type': 'bug.fixed',
            'timestamp': datetime.now().isoformat(),
            'data': {
                'bug_id': f'BUG-{uuid.uuid4().hex[:8]}',
                'files_changed': ['services/test.py', 'tests/test_service.py'],
                'bug_description': 'Test bug fix for demo',
                'module': 'test_service'
            },
            'metadata': {'source': 'demo_test'}
        }
        
        channel.basic_publish(
            exchange='business_events',
            routing_key='bug.fixed',
            body=json.dumps(bug_fix_message),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type='application/json'
            )
        )
        
        print("✅ Bug fix event published successfully!")
        
        # Publish user registration event
        user_reg_message = {
            'event_type': 'user.registered',
            'timestamp': datetime.now().isoformat(),
            'data': {
                'user_id': str(uuid.uuid4()),
                'email': f'testuser{uuid.uuid4().hex[:6]}@example.com',
                'name': 'Test User',
                'user_type': 'individual',
                'location': 'US/California'
            },
            'metadata': {'source': 'demo_test'}
        }
        
        channel.basic_publish(
            exchange='business_events',
            routing_key='user.registered',
            body=json.dumps(user_reg_message),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type='application/json'
            )
        )
        
        print("✅ User registration event published successfully!")
        
        connection.close()
        
        print("\n📊 Check the following:")
        print("1. Airflow UI: http://localhost:8081 (user: airflow, password: airflow)")
        print("2. RabbitMQ Management: http://localhost:15672 (user: admin, password: admin)")
        print("3. Look for workflow executions in Airflow DAGs")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Running simple platform test...")
    success = simple_publish_test()
    print(f"\n{'✅ Test completed successfully!' if success else '❌ Test failed!'}")
    sys.exit(0 if success else 1)