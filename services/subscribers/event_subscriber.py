"""
RabbitMQ Event Subscriber for workflow triggering
"""
import json
import logging
from typing import Callable, Dict, Any, Optional
import pika
from pika.exceptions import AMQPConnectionError

logger = logging.getLogger(__name__)


class EventSubscriber:
    """Subscribes to events from RabbitMQ"""
    
    def __init__(self, host: str = 'rabbitmq', port: int = 5672,
                 username: str = 'admin', password: str = 'admin'):
        self.host = host
        self.port = port
        self.credentials = pika.PlainCredentials(username, password)
        self.connection = None
        self.channel = None
        self.callbacks = {}
        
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
            
            # Declare exchange
            self.channel.exchange_declare(
                exchange='business_events',
                exchange_type='topic',
                durable=True
            )
            
            logger.info(f"Connected to RabbitMQ at {self.host}:{self.port}")
            
        except AMQPConnectionError as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}")
            raise
            
    def subscribe(self, event_pattern: str, queue_name: str, 
                 callback: Callable[[Dict[str, Any]], None]):
        """
        Subscribe to events matching a pattern
        
        Args:
            event_pattern: Event pattern to match (e.g., 'user.*', 'bug.fixed')
            queue_name: Name of the queue for this subscription
            callback: Function to call when event is received
        """
        if not self.channel:
            self.connect()
            
        # Declare queue
        self.channel.queue_declare(queue=queue_name, durable=True)
        
        # Bind queue to exchange with routing pattern
        self.channel.queue_bind(
            exchange='business_events',
            queue=queue_name,
            routing_key=event_pattern
        )
        
        # Store callback
        self.callbacks[queue_name] = callback
        
        logger.info(f"Subscribed to pattern '{event_pattern}' on queue '{queue_name}'")
        
    def process_message(self, ch, method, properties, body):
        """Process incoming message"""
        try:
            # Parse message
            message = json.loads(body)
            event_type = message.get('event_type')
            data = message.get('data')
            
            logger.info(f"Received event: {event_type}")
            
            # Get callback for this queue
            queue_name = method.routing_key
            callback = self.callbacks.get(queue_name)
            
            if callback:
                callback(message)
                
            # Acknowledge message
            ch.basic_ack(delivery_tag=method.delivery_tag)
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            # Reject message and requeue
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
            
    def start_consuming(self, queue_name: str):
        """Start consuming messages from a queue"""
        if not self.channel:
            self.connect()
            
        # Set up consumer
        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(
            queue=queue_name,
            on_message_callback=self.process_message
        )
        
        logger.info(f"Starting to consume from queue: {queue_name}")
        
        try:
            self.channel.start_consuming()
        except KeyboardInterrupt:
            logger.info("Stopping consumer...")
            self.channel.stop_consuming()
            self.connection.close()
            
    def check_for_message(self, queue_name: str, timeout: int = 30) -> Optional[Dict[str, Any]]:
        """
        Check for a single message (non-blocking for Airflow sensors)
        
        Args:
            queue_name: Queue to check
            timeout: Timeout in seconds
            
        Returns:
            Message data if available, None otherwise
        """
        if not self.channel:
            self.connect()
            
        try:
            # Get single message
            method_frame, header_frame, body = self.channel.basic_get(queue_name)
            
            if method_frame:
                # Parse message
                message = json.loads(body)
                
                # Acknowledge message
                self.channel.basic_ack(method_frame.delivery_tag)
                
                logger.info(f"Retrieved message from queue {queue_name}")
                return message
                
        except Exception as e:
            logger.error(f"Error checking for message: {e}")
            
        return None


class WorkflowEventSubscriber(EventSubscriber):
    """Specialized subscriber for workflow events"""
    
    def subscribe_to_bug_fixes(self, callback: Callable):
        """Subscribe to bug.fixed events"""
        self.subscribe(
            event_pattern='bug.fixed',
            queue_name='bug_fix_queue',
            callback=callback
        )
        
    def subscribe_to_user_registrations(self, callback: Callable):
        """Subscribe to user.registered events"""
        self.subscribe(
            event_pattern='user.registered',
            queue_name='user_registration_queue',
            callback=callback
        )
        
    def subscribe_to_test_results(self, callback: Callable):
        """Subscribe to test result events"""
        self.subscribe(
            event_pattern='tests.*',
            queue_name='test_results_queue',
            callback=callback
        )
        
    def subscribe_to_payments(self, callback: Callable):
        """Subscribe to payment events"""
        self.subscribe(
            event_pattern='payment.*',
            queue_name='payment_queue',
            callback=callback
        )