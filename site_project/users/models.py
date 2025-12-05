from django.db import models


class Player(models.Model):
    class Role(models.TextChoices):
        CREATOR = 'creator', 'Creator'
        GAMER = 'gamer', 'Gamer'
    
    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=128)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.GAMER)
    
    def __str__(self):
        return self.username
