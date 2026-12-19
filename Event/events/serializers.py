from rest_framework import serializers
from .models import Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class EventSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    organizer_email = serializers.EmailField(source="organizer.email", read_only=True)
    attendee_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "category", "category_name",
            "organizer", "organizer_email", "price", "max_capacity",
            "start_date", "is_active", "attendee_count",
        ]

    def get_attendee_count(self, obj):
        # Uses the annotation when present (list view), falls back to a count (create/update)
        value = getattr(obj, "attendee_count", None)
        return value if value is not None else obj.registrations.count()

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_max_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError("max_capacity must be at least 1.")
        return value