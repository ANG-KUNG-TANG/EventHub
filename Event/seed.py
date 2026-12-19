from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from events.models import Category, Event, Registration

User = get_user_model()
now = timezone.now()


def user(email, **extra):
    u, created = User.objects.get_or_create(email=email, defaults=extra)
    if created:
        u.set_password("StrongPass123")
        u.save()
    return u


org = user("org@example.com", full_name="Organizer One")
u1 = user("u1@example.com")
u2 = user("u2@example.com")
u3 = user("u3@example.com")

webdev, _ = Category.objects.get_or_create(slug="web-dev", defaults={"name": "Web Dev"})
ai, _ = Category.objects.get_or_create(slug="ai", defaults={"name": "AI"})
cloud, _ = Category.objects.get_or_create(slug="cloud", defaults={"name": "Cloud"})


def event(title, category, price, cap, days, active=True):
    e, _ = Event.objects.get_or_create(
        title=title,
        defaults=dict(category=category, organizer=org, price=price, max_capacity=cap,
                      start_date=now + timedelta(days=days), is_active=active),
    )
    return e


e1 = event("Django Summit", webdev, 120, 100, 10)
e2 = event("AI Meetup", ai, 30, 50, 20)
e3 = event("Cloud Expo", cloud, 200, 1, 30)
e4 = event("Old Webinar", cloud, 10, 20, -5, active=False)

for ev, usr in [(e1, u1), (e1, u2), (e2, u1), (e3, u1), (e3, u2)]:
    Registration.objects.get_or_create(event=ev, user=usr)

print("Users:", User.objects.count(), "| Categories:", Category.objects.count(),
      "| Events:", Event.objects.count(), "| Registrations:", Registration.objects.count())