#!/usr/bin/env python3
"""
Simple test to verify RabbitMQ connectivity
"""
import pika
import sys
import json
from datetime import datetime

def test_rabbitmq_connection():
    """Test basic RabbitMQ connection"""
    try:
        # Connect to RabbitMQ
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host='localhost',
                port=5672,
                credentials=pika.PlainCredentials('admin', 'admin')
            )
        )
        channel = connection.channel()
        
        # Declare exchange and queue for testing
        exchange_name = 'test_exchange'
        queue_name = 'test_queue'
        
        channel.exchange_declare(
            exchange=exchange_name,
            exchange_type='topic',
            durable=True
        )
        
        channel.queue_declare(queue=queue_name, durable=True)
        channel.queue_bind(
            exchange=exchange_name,
            queue=queue_name,
            routing_key='test.*'
        )
        
        # Publish a test message
        test_message = {
            'message': 'Hello from AI Automation Platform!',
            'timestamp': datetime.utcnow().isoformat(),
            'test': True
        }
        
        channel.basic_publish(
            exchange=exchange_name,
            routing_key='test.message',
            body=json.dumps(test_message),
            properties=pika.BasicProperties(
                delivery_mode=2,  # Make message persistent
                content_type='application/json'
            )
        )
        
        print("✅ Successfully connected to RabbitMQ!")
        print("✅ Exchange and queue created")
        print("✅ Test message published")
        
        # Try to consume the message
        method_frame, header_frame, body = channel.basic_get(queue_name)
        if method_frame:
            received_message = json.loads(body)
            print(f"✅ Test message received: {received_message['message']}")
            channel.basic_ack(method_frame.delivery_tag)
        else:
            print("⚠️  No message received")
            
        connection.close()
        print("✅ RabbitMQ test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ RabbitMQ connection failed: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Testing RabbitMQ connectivity...")
    success = test_rabbitmq_connection()
    sys.exit(0 if success else 1)