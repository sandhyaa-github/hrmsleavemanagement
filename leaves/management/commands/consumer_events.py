import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hrms_leave_management.settings')
django.setup()

from django.core.management.base import BaseCommand
from common.kafka_consumer import EventConsumer

class Command(BaseCommand):
    help = 'Run Kafka event consumer for leave management system'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting Kafka consumer...'))
        self.stdout.write('Listening to topics: leave-events, policy-events, notification-events')
        
        consumer = EventConsumer(
            topics=['leave-events', 'policy-events', 'notification-events'],
            group_id='hrms-leave-service'
        )
        
        try:
            consumer.process_messages()
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\nShutting down consumer...'))
            consumer.close()
            self.stdout.write(self.style.SUCCESS('Consumer stopped successfully'))