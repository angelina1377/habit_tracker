from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from .models import Habit


@shared_task
def send_habit_reminder(habit_id):
    """Отправляет напоминание о привычке на почту владельца."""
    try:
        habit = Habit.objects.select_related('owner').get(id=habit_id)
    except Habit.DoesNotExist:
        return f"Habit {habit_id} not found, reminder skipped"

    recipient = habit.owner.email
    if not recipient:
        return f"Habit {habit_id}: owner has no email, reminder skipped"

    send_mail(
        subject=f"Напоминание: {habit.action}",
        message=(
            f"Привет, {habit.owner.username}!\n\n"
            f"В {habit.time.strftime('%H:%M')} в «{habit.place}» тебе нужно выполнить: "
            f"{habit.action} ({habit.duration} сек.).\n\n"
            f"Не забудь — награда: {habit.reward or habit.related_habit or 'просто удовольствие от выполнения'}"
        ),
        from_email=None,  # возьмётся из DEFAULT_FROM_EMAIL
        recipient_list=[recipient],
        fail_silently=False,
    )
    return f"Reminder for habit {habit_id} sent to {recipient}"


@shared_task
def check_reminders():
    """Раз в час ищет привычки, время которых близко, а срок периодичности наступил."""
    now = timezone.localtime()
    sent = 0
    for habit in Habit.objects.all():
        if not habit.owner.email:
            continue

        # 1. Проверяем время: до выполнения осталось не больше часа
        target_minutes = habit.time.hour * 60 + habit.time.minute
        now_minutes = now.hour * 60 + now.minute
        minutes_left = (target_minutes - now_minutes) % (24 * 60)
        if not (0 < minutes_left <= 60):
            continue

        # 2. Не шлём дважды за один день
        if habit.last_reminder and timezone.localtime(habit.last_reminder).date() == now.date():
            continue

        # 3. Периодичность: прошло ли достаточно дней с последнего напоминания
        last = habit.last_reminder or habit.created_at
        days_since = (now.date() - timezone.localtime(last).date()).days
        if days_since < habit.periodicity - 1:
            continue

        send_habit_reminder.delay(habit.id)
        habit.last_reminder = now
        habit.save(update_fields=['last_reminder'])
        sent += 1
    return f"Scheduled {sent} reminders"
