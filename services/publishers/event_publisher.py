"""
RabbitMQ Event Publisher for workflow communication
"""
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import pika
from pika.exceptions import AMQPConnectionError, AMQPChannelError

logger = logging.getLogger(__name__)


class EventPublisher:
    """Publishes events to RabbitMQ for workflow triggering"""
    
    def __init__(self, host: str = 'rabbitmq', port: int = 5672, 
                 username: str = 'admin', password: str = 'admin'):
        self.host = host
        self.port = port
        self.credentials = pika.PlainCredentials(username, password)
        self.connection = None
        self.channel = None
        
    def connect(self):
        """Establish connection to RabbitMQ"""
        try:
            parameters = pika.ConnectionParameters(
                host=self.host,
                port=self.port,
                credentials=self.credentials,
                heartbeat=600,
                blocked_connection_timeout=300
            )
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Declare exchanges for different event types
            self.channel.exchange_declare(
                exchange='business_events',
                exchange_type='topic',
                durable=True
            )
            
            logger.info(f"Connected to RabbitMQ at {self.host}:{self.port}")
            
        except AMQPConnectionError as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}")
            raise
            
    def disconnect(self):
        """Close RabbitMQ connection"""
        if self.connection and not self.connection.is_closed:
            self.connection.close()
            logger.info("Disconnected from RabbitMQ")
            
    def publish_event(self, event_type: str, data: Dict[str, Any], 
                     metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Publish an event to RabbitMQ
        
        Args:
            event_type: The type of event (e.g., 'user.registered', 'bug.fixed')
            data: The event data payload
            metadata: Optional metadata about the event
            
        Returns:
            bool: True if published successfully
        """
        if not self.channel or self.connection.is_closed:
            self.connect()
            
        try:
            # Prepare message
            message = {
                'event_type': event_type,
                'timestamp': datetime.utcnow().isoformat(),
                'data': data,
                'metadata': metadata or {}
            }
            
            # Publish message
            self.channel.basic_publish(
                exchange='business_events',
                routing_key=event_type,
                body=json.dumps(message),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # Make message persistent
                    content_type='application/json'
                )
            )
            
            logger.info(f"Published event: {event_type}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to publish event {event_type}: {e}")
            return False
            
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()


class WorkflowEventPublisher(EventPublisher):
    """Specialized publisher for workflow-specific events"""
    
    def publish_bug_fixed(self, bug_id: str, files_changed: list, 
                         description: str, module: str):
        """Publish bug.fixed event"""
        return self.publish_event(
            event_type='bug.fixed',
            data={
                'bug_id': bug_id,
                'files_changed': files_changed,
                'bug_description': description,
                'module': module
            },
            metadata={'source': 'git_webhook'}
        )
        
    def publish_user_registered(self, user_id: str, email: str, 
                               name: str, user_type: str, location: str = None):
        """Publish user.registered event"""
        return self.publish_event(
            event_type='user.registered',
            data={
                'user_id': user_id,
                'email': email,
                'name': name,
                'user_type': user_type,
                'location': location
            },
            metadata={'source': 'registration_api'}
        )
        
    def publish_test_results(self, test_status: str, coverage: float, 
                           failed_tests: list = None):
        """Publish test result events"""
        event_type = 'tests.passed' if test_status == 'success' else 'tests.failed'
        return self.publish_event(
            event_type=event_type,
            data={
                'status': test_status,
                'coverage': coverage,
                'failed_tests': failed_tests or []
            },
            metadata={'source': 'ci_pipeline'}
        )
        
    def publish_payment_processed(self, order_id: str, amount: float, 
                                 customer_id: str, items: list):
        """Publish payment.processed event"""
        return self.publish_event(
            event_type='payment.processed',
            data={
                'order_id': order_id,
                'amount': amount,
                'customer_id': customer_id,
                'items': items
            },
            metadata={'source': 'payment_gateway'}
        )