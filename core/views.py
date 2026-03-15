from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import ScheduledMessage
from .tasks import send_scheduled_message
from django.contrib import messages

@login_required
def dashboard(request):
    if request.method == 'POST':
        try:
            recipient_name = request.POST.get('recipient_name')
            chat_id = request.POST.get('telegram_chat_id')
            occasion = request.POST.get('occasion')
            custom_message = request.POST.get('custom_message')
            schedule_date = request.POST.get('schedule_date')
            schedule_time = request.POST.get('schedule_time')
            is_recurring = request.POST.get('is_recurring') == 'on'
            
            schedule_datetime_str = f"{schedule_date} {schedule_time}"
            schedule_datetime = timezone.datetime.strptime(schedule_datetime_str, "%Y-%m-%d %H:%M")
            
            schedule_datetime = timezone.make_aware(schedule_datetime, timezone.get_current_timezone())

            new_message = ScheduledMessage.objects.create(
                user=request.user,
                recipient_name=recipient_name,
                telegram_chat_id=chat_id,
                occasion=occasion,
                custom_message=custom_message,
                schedule_datetime=schedule_datetime,
                is_recurring=is_recurring
            )

            send_scheduled_message.apply_async(
                args=[new_message.id],
                eta=schedule_datetime
            )
            
            # Message creation lines are now removed.
            return redirect('dashboard')

        except Exception as e:
            # Error message creation is also removed.
            # You might want to print the error for debugging purposes.
            print(f"An error occurred: {e}") 
            return redirect('dashboard')
    
    # GET request: Display the dashboard
    scheduled_messages = ScheduledMessage.objects.filter(user=request.user).order_by('schedule_datetime')
    context = {
        'messages': scheduled_messages,
        'occasion_choices': ScheduledMessage.OccasionChoices.choices,
    }
    return render(request, 'core/dashboard.html', context)