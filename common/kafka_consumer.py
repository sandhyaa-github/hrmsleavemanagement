from kafka import KafkaConsumer
import json
import logging
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)

class EventConsumer:
    """Kafka consumer for processing events"""
    
    def __init__(self, topics, group_id):
        self.topics = topics
        self.group_id = group_id
        self.consumer = None
        self._initialize()
    
    def _initialize(self):
        """Initialize Kafka consumer"""
        try:
            self.consumer = KafkaConsumer(
                *self.topics,
                bootstrap_servers=getattr(settings, 'KAFKA_BOOTSTRAP_SERVERS', ['localhost:9092']),
                group_id=self.group_id,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='earliest',
                enable_auto_commit=True
            )
            logger.info(f"Kafka consumer initialized for topics: {self.topics}")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka consumer: {e}")
    
    def process_messages(self):
        """Process messages from Kafka"""
        if not self.consumer:
            logger.error("Consumer not initialized")
            return
        
        logger.info("Starting to consume messages...")
        
        for message in self.consumer:
            try:
                event_data = message.value
                self._handle_event(event_data)
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    
    def _handle_event(self, event_data):
        """Route events to appropriate handlers"""
        event_type = event_data.get('event_type')
        
        if event_type == 'NOTIFICATION_REQUIRED':
            self._handle_notification(event_data)
        elif event_type == 'LEAVE_APPLIED':
            self._handle_leave_applied(event_data)
        elif event_type == 'LEAVE_APPROVED':
            self._handle_leave_approved(event_data)
        elif event_type == 'LEAVE_REJECTED':
            self._handle_leave_rejected(event_data)
        elif event_type == 'POLICY_CREATED':
            self._handle_policy_created(event_data)
        else:
            logger.info(f"Unhandled event type: {event_type}")
    
    def _handle_notification(self, event_data):
        """Handle notification events"""
        notification_type = event_data.get('type')
        recipient_id = event_data.get('recipient')
        
        # Import here to avoid circular imports
        from employees.models import Employee
        
        try:
            recipient = Employee.objects.get(id=recipient_id)
            
            if notification_type == 'LEAVE_APPROVAL_PENDING':
                self._send_approval_notification(recipient, event_data)
            elif notification_type == 'LEAVE_APPROVED':
                self._send_leave_approved_notification(recipient, event_data)
            elif notification_type == 'LEAVE_REJECTED':
                self._send_leave_rejected_notification(recipient, event_data)
        except Employee.DoesNotExist:
            logger.error(f"Employee not found: {recipient_id}")
    
    def _send_approval_notification(self, recipient, event_data):
        """Send notification to approver"""
        subject = "Leave Approval Pending"
        message = f"You have a new leave request pending your approval."
        
        # In production, send actual email
        logger.info(f"Sending approval notification to {recipient.email}")
        # send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [recipient.email])
    
    def _send_leave_approved_notification(self, recipient, event_data):
        """Send notification when leave is approved"""
        subject = "Leave Request Approved"
        message = f"Your leave request has been approved."
        
        logger.info(f"Sending approval confirmation to {recipient.email}")
        # send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [recipient.email])
    
    def _send_leave_rejected_notification(self, recipient, event_data):
        """Send notification when leave is rejected"""
        subject = "Leave Request Rejected"
        message = f"Your leave request has been rejected."
        
        logger.info(f"Sending rejection notification to {recipient.email}")
        # send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [recipient.email])
    
    def _handle_leave_applied(self, event_data):
        """Handle leave application event"""
        logger.info(f"Leave applied: {event_data.get('leave_request_id')}")
        # Additional processing like updating analytics, etc.
    
    def _handle_leave_approved(self, event_data):
        """Handle leave approval event"""
        logger.info(f"Leave approved: {event_data.get('leave_request_id')}")
        # Update any dependent systems
    
    def _handle_leave_rejected(self, event_data):
        """Handle leave rejection event"""
        logger.info(f"Leave rejected: {event_data.get('leave_request_id')}")
    
    def _handle_policy_created(self, event_data):
        """Handle policy creation event"""
        logger.info(f"Policy created: {event_data.get('policy_id')}")
        # Notify all employees about new policy
    
    def close(self):
        """Close consumer connection"""
        if self.consumer:
            self.consumer.close()


# Django management command to run consumer
# Create this in: leaves/management/commands/consume_events.py
"""
from django.core.management.base import BaseCommand
from common.kafka_consumer import EventConsumer

class Command(BaseCommand):
    help = 'Run Kafka event consumer'

    def handle(self, *args, **options):
        consumer = EventConsumer(
            topics=['leave-events', 'policy-events', 'notification-events'],
            group_id='hrms-leave-service'
        )
        self.stdout.write('Starting Kafka consumer...')
        try:
            consumer.process_messages()
        except KeyboardInterrupt:
            self.stdout.write('Shutting down consumer...')
            consumer.close()
"""