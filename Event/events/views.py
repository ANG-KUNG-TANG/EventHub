from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import EventFilter
from .models import Category, Event
from .serializers import CategorySerializer, EventSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class EventViewSet(viewsets.ModelViewSet):
    """
    list     GET    /api/events/            200
    create   POST   /api/events/            201 / 400
    retrieve GET    /api/events/{id}/       200 / 404
    update   PUT    /api/events/{id}/       200 / 400 / 404
    partial  PATCH  /api/events/{id}/       200 / 400 / 404
    destroy  DELETE /api/events/{id}/       204 / 404
    """
    serializer_class = EventSerializer
    filterset_class = EventFilter
    search_fields = ["title", "description"]
    ordering_fields = ["price", "start_date", "title"]

    def get_queryset(self):
        # Optimized: select_related (category, organizer) + prefetch_related (attendees)
        return Event.objects.with_details()

    @action(detail=False, methods=["get"], url_path="cheap-or-webdev")
    def cheap_or_webdev(self, request):
        """Events where price < 50.00 OR category slug is 'web-dev' (Q objects)."""
        qs = self.filter_queryset(self.get_queryset().cheap_or_webdev())
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(self.get_serializer(page, many=True).data)
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=False, methods=["get"])
    def overbooked(self, request):
        """Events where registered attendees exceed max_capacity (F expression)."""
        qs = Event.objects.overbooked()
        data = [
            {
                "id": e.id,
                "title": e.title,
                "max_capacity": e.max_capacity,
                "registered": e.registered,
            }
            for e in qs
        ]
        return Response(data)