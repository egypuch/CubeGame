from django.contrib import admin
from .models import Dice, Room


@admin.register(Dice)
class DiceAdmin(admin.ModelAdmin):
    list_display = ['title', 'faces']
    search_fields = ['title']


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'dice']
    search_fields = ['name']
    filter_horizontal = ['players']
