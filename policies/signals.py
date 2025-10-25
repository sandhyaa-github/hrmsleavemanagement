from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import LeavePolicy
from kafka import KafkaProducer
import json

producer = KafkaProducer(bootstrap_servers=['localhost:9092'],
                         value_serializer=lambda v: json.dumps(v).encode('utf-8'))

@receiver(post_save, sender=LeavePolicy)
def policy_changed(sender, instance, created, **kwargs):
    event = 'policy_created' if created else 'policy_updated'
    producer.send('policy_events', {
        'event': event,
        'policy_id': instance.id,
        'organization_id': instance.organizations.id,
        'version': instance.version
    })
    producer.flush()
