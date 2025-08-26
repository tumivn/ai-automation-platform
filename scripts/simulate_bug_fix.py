#!/usr/bin/env python3
"""
Simulate a bug fix event to trigger the testing workflow
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.publishers.event_publisher import WorkflowEventPublisher
import argparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def simulate_bug_fix():
    """Simulate a bug.fixed event"""
    
    publisher = WorkflowEventPublisher(
        host='localhost',  # Use localhost when running outside Docker
        port=5672,
        username='admin',
        password='admin'
    )
    
    try:
        publisher.connect()
        
        # Simulate bug fix data
        success = publisher.publish_bug_fixed(
            bug_id='BUG-1234',
            files_changed=[
                'services/payment/processor.py',
                'services/payment/validator.py',
                'tests/test_payment.py'
            ],
            description='Fixed payment validation issue causing incorrect tax calculation',
            module='payment'
        )
        
        if success:
            logger.info("✅ Bug fix event published successfully!")
            logger.info("Check Airflow UI to see the testing workflow triggered")
        else:
            logger.error("❌ Failed to publish bug fix event")
            
    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        publisher.disconnect()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate bug fix event")
    parser.add_argument('--bug-id', default='BUG-1234', help='Bug ID')
    parser.add_argument('--module', default='payment', help='Affected module')
    
    args = parser.parse_args()
    
    print("🐛 Simulating bug fix event...")
    simulate_bug_fix()
    print("\n📊 Check the following:")
    print("1. Airflow UI: http://localhost:8080")
    print("2. RabbitMQ Management: http://localhost:15672")
    print("3. Look for 'bug_fix_testing_workflow' in Airflow")