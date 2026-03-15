from django.db import models

# Create your models here.
# core/models.py
from django.db import models
from django.contrib.auth.models import User

class ScheduledMessage(models.Model):
    class OccasionChoices(models.TextChoices):
        BIRTHDAY = 'Birthday', 'Birthday'
        ANNIVERSARY = 'Anniversary', 'Anniversary'
        FRIENDSHIP_DAY = 'Friendship Day', 'Friendship Day'
        VALENTINES_DAY = "Valentine's Day", "Valentine's Day"
        OTHER = 'Other', 'Other'

    class StatusChoices(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        SENT = 'Sent', 'Sent'
        FAILED = 'Failed', 'Failed'

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    recipient_name = models.CharField(max_length=100)
    telegram_chat_id = models.CharField(max_length=50)
    occasion = models.CharField(max_length=50, choices=OccasionChoices.choices)
    custom_message = models.TextField(blank=True, null=True, help_text="Your custom message. If left blank, an AI message will be generated.")
    schedule_datetime = models.DateTimeField()
    is_recurring = models.BooleanField(default=False, help_text="Should this message be sent every year?")
    status = models.CharField(max_length=10, choices=StatusChoices.choices, default=StatusChoices.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    

    def __str__(self):
        return f"Message for {self.recipient_name} on {self.occasion} at {self.schedule_datetime}"
    