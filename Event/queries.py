from django.db import connection
from django.db.models import Count, F, Q
from django.test.utils import CaptureQueriesContext

from events.models import Event

print("=== N+1 BEFORE ===")
with CaptureQueriesContext(connection) as before:
    for e in Event.objects.filter(is_active=True):
        print(e.title, "|", e.category.name, "|", e.organizer.email,
              "|", [a.email for a in e.attendees.all()])
print("BEFORE:", len(before), "queries\n")

print("=== N+1 AFTER (select_related + prefetch_related) ===")
with CaptureQueriesContext(connection) as after:
    for e in Event.objects.active().with_details():
        print(e.title, "|", e.category.name, "|", e.organizer.email,
              "|", [a.email for a in e.attendees.all()])
print("AFTER:", len(after), "queries\n")

print("=== Q objects: price < 50 OR category slug 'web-dev' ===")
qs = Event.objects.filter(Q(price__lt=50) | Q(category__slug="web-dev"))
for e in qs:
    print(e.title, "|", e.price, "|", e.category.slug)
print(qs.query, "\n")

print("=== F expression: registered > max_capacity ===")
qs = Event.objects.annotate(registered=Count("registrations")).filter(registered__gt=F("max_capacity"))
for e in qs:
    print(e.title, "| registered:", e.registered, "| max:", e.max_capacity)
print(qs.query)