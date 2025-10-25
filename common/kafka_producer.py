from kafka import KafkaProducer
import json
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class EventProducer:
    """Kafka producer for publishing events"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize Kafka producer"""
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=getattr(settings, 'KAFKA_BOOTSTRAP_SERVERS', ['localhost:9092']),
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',  # Wait for all replicas
                retries=3
            )
            logger.info("Kafka producer initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            self.producer = None
    
    def publish(self, topic, key, message):
        """Publish message to Kafka topic"""
        if not self.producer:
            logger.warning("Kafka producer not available, message not sent")
            return False
        
        try:
            future = self.producer.send(topic, key=key, value=message)
            future.get(timeout=10)  # Wait for send to complete
            logger.info(f"Message published to {topic}: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to publish message to {topic}: {e}")
            return False
    
    def close(self):
        """Close producer connection"""
        if self.producer:
            self.producer.close()


def publish_policy_event(event_type, policy, additional_data=None):
    """Publish policy-related events"""
    producer = EventProducer()
    
    event_data = {
        'event_type': event_type,
        'timestamp': policy.updated_at.isoformat(),
        'organization_id': str(policy.organizations.id),
        'policy_id': str(policy.id),
        'policy_name': policy.policy_name,
        'policy_type': policy.policy_type,
        'version': policy.version,
        'created_by': str(policy.created_by.id) if policy.created_by else None,
    }
    
    if additional_data:
        event_data.update(additional_data)
    
    producer.publish(
        topic='policy-events',
        key=str(policy.id),
        message=event_data
    )


def publish_leave_event(event_type, leave_request, additional_data=None):
    """Publish leave request-related events"""
    producer = EventProducer()
    
    event_data = {
        'event_type': event_type,
        'timestamp': leave_request.updated_at.isoformat(),
        'organization_id': str(leave_request.organizations.id),
        'leave_request_id': str(leave_request.id),
        'employee_id': str(leave_request.employee.id),
        'policy_id': str(leave_request.policy.id),
        'policy_type': leave_request.policy.policy_type,
        'status': leave_request.status,
        'start_date': str(leave_request.start_date),
        'end_date': str(leave_request.end_date),
        'leave_days': float(leave_request.leave_days),
    }
    
    if additional_data:
        event_data.update(additional_data)
    
    producer.publish(
        topic='leave-events',
        key=str(leave_request.id),
        message=event_data
    )


def publish_notification_event(notification_type, recipient_id, subject, message, metadata=None):
    """Publish notification events"""
    producer = EventProducer()
    
    event_data = {
        'event_type': 'NOTIFICATION',
        'notification_type': notification_type,
        'recipient_id': str(recipient_id),
        'subject': subject,
        'message': message,
        'metadata': metadata or {}
    }
    
    producer.publish(
        topic='notification-events',
        key=str(recipient_id),
        message=event_data
    )