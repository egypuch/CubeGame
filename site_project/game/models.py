from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from users.models import Player


class Dice(models.Model):
    title = models.CharField(max_length=100)
    faces = models.IntegerField(
        validators=[MinValueValidator(4), MaxValueValidator(100)]
    )
    
    def __str__(self):
        return f"{self.title} ({self.faces}-sided)"


class Room(models.Model):
    name = models.CharField(max_length=100, unique=True)
    dice = models.ForeignKey(Dice, on_delete=models.CASCADE)
    players = models.ManyToManyField(Player, blank=True)
    max_players = models.IntegerField(default=10)
    
    def __str__(self):
        return self.name


class DiceRoll(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    result = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
