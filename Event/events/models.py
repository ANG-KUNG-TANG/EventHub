from django.conf import settings
from django.db import models
from django.db.models import Count, F, Q


class EventQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def with_details(self):
        """Single-query fetch of category + organizer, one extra query for attendees."""
        return (
            self.select_related("category", "organizer")
            .prefetch_related("attendees")
            .annotate(attendee_count=Count("registrations", distinct=True))
            .order_by("start_date", "id")
        )
        
    def cheap_or_webdev(self):
        return self.filter(Q(price__lt=50) | Q(category__slug="web-dev"))

    def overbooked(self):
        return self.annotate(registered=Count("registrations")).filter(
            registered__gt=F("max_capacity")
        )


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="events")
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organized_events"
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through="Registration", related_name="attending_events", blank=True
    )
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_capacity = models.PositiveIntegerField(default=100)
    start_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ["start_date"]

    def __str__(self):
        return self.title


class Registration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="registrations"
    )
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["event", "user"], name="unique_registration")
        ]

    def __str__(self):
        return f"{self.user} -> {self.event}"