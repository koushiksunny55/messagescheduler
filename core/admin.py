from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import ScheduledMessage

@admin.register(ScheduledMessage)
class ScheduledMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipient_name', 'occasion', 'schedule_datetime', 'status', 'is_recurring')
    list_filter = ('status', 'occasion', 'is_recurring')
    search_fields = ('recipient_name', 'user__username')
