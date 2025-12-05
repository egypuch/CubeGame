from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from users.models import Player
from game.models import Room, DiceRoll
from django.contrib.auth.hashers import make_password, check_password
import random
import json


def auth_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if action == 'login':
            try:
                player = Player.objects.get(username=username)
                if check_password(password, player.password):
                    request.session['player_id'] = player.id
                    return redirect('game_home')
                else:
                    messages.error(request, 'Неверные учетные данные')
            except Player.DoesNotExist:
                messages.error(request, 'Игрок не найден')
        
        elif action == 'register':
            confirm_password = request.POST.get('confirm_password')
            
            if password != confirm_password:
                messages.error(request, 'Пароли не совпадают')
            elif Player.objects.filter(username=username).exists():
                messages.error(request, 'Имя пользователя уже существует')
            else:
                Player.objects.create(
                    username=username,
                    password=make_password(password),
                    role=Player.Role.GAMER
                )
                messages.success(request, 'Регистрация прошла успешно')
                return redirect('auth')
    
    return render(request, 'site_app/auth.html')


def home_view(request):
    player_id = request.session.get('player_id')
    if not player_id:
        return redirect('auth')
    
    # Check for room deletion message
    message = request.GET.get('message')
    if message:
        messages.info(request, message)
    
    try:
        player = Player.objects.get(id=player_id)
        
        # Remove player from all rooms when going to home
        for room in player.room_set.all():
            room.players.remove(player)
            # If creator left, delete room
            if player.role == Player.Role.CREATOR:
                room.delete()
            # If no players left, delete room
            elif room.players.count() == 0:
                room.delete()
        
        # Reset role to gamer
        player.role = Player.Role.GAMER
        player.save()
        
    except Player.DoesNotExist:
        return redirect('auth')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'update_profile':
            new_username = request.POST.get('username')
            if new_username and new_username != player.username:
                if not Player.objects.filter(username=new_username).exists():
                    player.username = new_username
                    player.save()
                    messages.success(request, 'Профиль успешно обновлен')
        
        elif action == 'create_room':
            room_name = request.POST.get('room_name')
            dice_id = request.POST.get('dice_id')
            max_players = request.POST.get('max_players', 10)
            
            if room_name and dice_id:
                if not Room.objects.filter(name=room_name).exists():
                    from game.models import Dice
                    dice = Dice.objects.get(id=dice_id)
                    room = Room.objects.create(
                        name=room_name, 
                        dice=dice, 
                        max_players=int(max_players)
                    )
                    room.players.add(player)
                    player.role = Player.Role.CREATOR
                    player.save()
                    return redirect(f'/game/room?id={room.id}')
                else:
                    messages.error(request, 'Название комнаты уже существует')
    
    from game.models import Dice
    rooms = Room.objects.all()
    dice_options = Dice.objects.all()
    return render(request, 'site_app/home.html', {
        'player': player,
        'rooms': rooms,
        'dice_options': dice_options
    })


def room_view(request):
    player_id = request.session.get('player_id')
    if not player_id:
        return redirect('auth')
    
    room_id = request.GET.get('id')
    if not room_id:
        return redirect('game_home')
    
    try:
        player = Player.objects.get(id=player_id)
        room = Room.objects.get(id=room_id)
    except (Player.DoesNotExist, Room.DoesNotExist):
        return redirect('game_home')
    
    # Check if room is full
    if room.players.count() >= room.max_players and player not in room.players.all():
        messages.error(request, 'Комната заполнена')
        return redirect('game_home')
    
    # Add player to room if not already in it
    if player not in room.players.all():
        room.players.add(player)
        if player.role != Player.Role.CREATOR:
            player.role = Player.Role.GAMER
            player.save()
    
    # Handle room settings update (only for creator)
    if request.method == 'POST' and player.role == Player.Role.CREATOR:
        new_dice_id = request.POST.get('dice_id')
        new_max_players = request.POST.get('max_players')
        
        if new_dice_id:
            from game.models import Dice
            try:
                new_dice = Dice.objects.get(id=new_dice_id)
                room.dice = new_dice
            except Dice.DoesNotExist:
                pass
        
        if new_max_players:
            try:
                max_players = int(new_max_players)
                if max_players >= room.players.count():
                    room.max_players = max_players
            except ValueError:
                pass
        
        room.save()
        messages.success(request, 'Настройки комнаты обновлены')
    
    from game.models import Dice
    dice_options = Dice.objects.all()
    invite_url = request.build_absolute_uri(f'/game/room?id={room.id}')
    
    recent_rolls = DiceRoll.objects.filter(room=room)[:10]
    
    return render(request, 'site_app/room.html', {
        'player': player,
        'room': room,
        'dice_options': dice_options,
        'invite_url': invite_url,
        'is_creator': player.role == Player.Role.CREATOR,
        'recent_rolls': recent_rolls
    })


def room_status_api(request):
    room_id = request.GET.get('room_id')
    if not room_id:
        return JsonResponse({'error': 'No room_id'})
    
    try:
        room = Room.objects.get(id=room_id)
        players = [{
            'username': p.username,
            'role': p.get_role_display()
        } for p in room.players.all()]
        
        recent_rolls = [{
            'player': roll.player.username,
            'result': roll.result,
            'timestamp': roll.timestamp.strftime('%H:%M:%S'),
            'id': roll.id
        } for roll in DiceRoll.objects.filter(room=room)[:5]]
        
        latest_roll = DiceRoll.objects.filter(room=room).first()
        latest_roll_id = latest_roll.id if latest_roll else 0
        
        return JsonResponse({
            'players': players,
            'player_count': room.players.count(),
            'max_players': room.max_players,
            'dice': str(room.dice),
            'recent_rolls': recent_rolls,
            'latest_roll_id': latest_roll_id
        })
    except Room.DoesNotExist:
        return JsonResponse({'error': 'Room deleted', 'redirect': True})


@csrf_exempt
def roll_dice_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'})
    
    player_id = request.session.get('player_id')
    if not player_id:
        return JsonResponse({'error': 'Not authenticated'})
    
    data = json.loads(request.body)
    room_id = data.get('room_id')
    
    try:
        player = Player.objects.get(id=player_id)
        room = Room.objects.get(id=room_id)
        
        if player not in room.players.all():
            return JsonResponse({'error': 'Not in room'})
        
        result = random.randint(1, room.dice.faces)
        DiceRoll.objects.create(
            room=room,
            player=player,
            result=result
        )
        
        return JsonResponse({
            'success': True,
            'result': result,
            'player': player.username
        })
    except (Player.DoesNotExist, Room.DoesNotExist):
        return JsonResponse({'error': 'Invalid data'})


def rooms_list_api(request):
    rooms = Room.objects.all()
    rooms_data = [{
        'id': room.id,
        'name': room.name,
        'dice': str(room.dice),
        'player_count': room.players.count(),
        'max_players': room.max_players
    } for room in rooms]
    
    return JsonResponse({
        'rooms': rooms_data
    })


def logout_view(request):
    player_id = request.session.get('player_id')
    if player_id:
        try:
            player = Player.objects.get(id=player_id)
            # Remove player from all rooms
            for room in player.room_set.all():
                room.players.remove(player)
                # If creator left, delete room
                if player.role == Player.Role.CREATOR:
                    room.delete()
                # If no players left, delete room
                elif room.players.count() == 0:
                    room.delete()
        except Player.DoesNotExist:
            pass
    
    # Clear session
    request.session.flush()
    return redirect('auth')


def about_view(request):
    return render(request, 'site_app/about.html')
