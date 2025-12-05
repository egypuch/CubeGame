from django.core.management.base import BaseCommand
from game.models import Dice


class Command(BaseCommand):
    help = 'Populate dice with default values'

    def handle(self, *args, **options):
        dice_data = [
            ('d4', 4),
            ('d6', 6),
            ('d10', 10),
            ('d20', 20),
            ('d100', 100),
        ]
        
        for title, faces in dice_data:
            dice, created = Dice.objects.get_or_create(
                title=title,
                defaults={'faces': faces}
            )
            if created:
                self.stdout.write(f'Created dice: {dice}')
            else:
                self.stdout.write(f'Dice already exists: {dice}')
        
        self.stdout.write(self.style.SUCCESS('Successfully populated dice'))