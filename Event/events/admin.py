from django.contrib import admin
from .models import Category, Event, Registration

admin.site.register(Category, admin.ModelAdmin)
admin.site.register(Event)
admin.site.register(Registration)