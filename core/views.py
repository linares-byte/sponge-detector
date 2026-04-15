from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from PIL import Image
from django.conf import settings
import imagehash
from .tmdb_utils import get_episodes, get_segment_durations  
from .forms import EpisodeForm, EpisodeEditForm  # ← Importar ambos formularios
from .utils import extract_frames_from_video
from .models import Frame, Search, Feedback, Episode
from .tmdb_utils import get_episodes
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .forms import CustomUserCreationForm, CustomUserChangeForm
from django.core.paginator import Paginator

# Vista de inicio 
def home(request):
    return render(request, 'core/home.html')

# Vista de registro de usuarios
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, '¡Registro exitoso! Bienvenido a Sponge Detector.')
            return redirect('home')
        else:
            messages.error(request, 'Error en el registro. Revisa los datos.')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/register.html', {'form': form})

# Vista para subir videos 
@staff_member_required
def upload_video(request):
    if request.method == 'POST':
        season = request.POST.get('season')
        episode_number = request.POST.get('episode_number')
        title = request.POST.get('title')
        video = request.FILES.get('video')
        
        if not all([season, episode_number, title, video]):
            messages.error(request, 'Todos los campos son obligatorios')
            return redirect('upload_video')
        
        
        segment_config = get_segment_durations(int(season), int(episode_number))
        
        
        if Episode.objects.filter(season=season, episode_number=episode_number, segment=1).exists():
            messages.error(request, f'El episodio S{season}E{episode_number} ya existe.')
            return redirect('upload_video')
        
        
        episode = Episode.objects.create(
            title=title,
            season=int(season),
            episode_number=int(episode_number),
            segment=1,
            video=video
        )
        
        try:
           
            frames_per_segment = extract_frames_from_video(
                episode.id, 
                episode.video.path, 
                segment_config=segment_config
            )
            
            total_frames = sum(frames_per_segment.values())
            segments_created = len(frames_per_segment)
            
            messages.success(
                request, 
                f' Episodio "{title}" procesado correctamente.\n'
                f' {segments_created} segmentos creados\n'
                f' {total_frames} frames extraídos'
            )
            
            return render(request, 'core/upload_success.html', {
                'episode': episode,
                'frames': total_frames,
                'has_segments': True,
                'segments': frames_per_segment
            })
            
        except Exception as e:
            messages.error(request, f'Error al procesar el video: {str(e)}')
            episode.delete()
            return redirect('upload_video')
    
    
    from .tmdb_utils import get_seasons
    seasons = get_seasons()
    return render(request, 'core/upload_video.html', {'seasons': seasons})

# Vista para buscar imágenes
@login_required
def search_image(request):
    if request.method == 'POST' and request.FILES.get('image'):
        uploaded = request.FILES['image']
        
        pil_img = Image.open(uploaded)
        user_hash = imagehash.phash(pil_img)
        
        best_frame = None
        best_distance = 64  
        
        
        for frame in Frame.objects.all():
            frame_hash = imagehash.hex_to_hash(frame.hash)
            distance = user_hash - frame_hash
            if distance < best_distance:
                best_distance = distance
                best_frame = frame
        
        
        if not best_frame:
            messages.error(request, 'No se encontró ningún frame coincidente.')
            return render(request, 'core/search_form.html')
        
        
        search = Search.objects.create(
            user=request.user,
            uploaded_image=uploaded,
            result_frame=best_frame,
            distance=best_distance
        )
        
        
        similarity = max(0, 100 - (best_distance / 64 * 100))
        
        
        episode = best_frame.episode
        
       
        segment_info = ""
        if episode.segment > 1:
            segment_info = f" (Segmento {episode.segment})"
        
        context = {
            'search': search,
            'episode': episode,
            'minute': best_frame.minute,  
            'similarity': round(similarity, 2),
            'segment_info': segment_info,
        }
        return render(request, 'core/result.html', context)
    
    return render(request, 'core/search_form.html')

@login_required
def feedback(request, search_id, is_correct):
    """Vista para que el usuario indique si el resultado fue correcto"""
    try:
        search = Search.objects.get(id=search_id, user=request.user)
        Feedback.objects.update_or_create(
            search=search,
            defaults={'is_correct': is_correct == 'true'}
        )
    except Search.DoesNotExist:
        pass  
    
    return redirect('search')

def ajax_get_episodes(request):
    season = request.GET.get('season')
    if season:
        episodes = get_episodes(int(season))
        return JsonResponse({'episodes': episodes})
    return JsonResponse({'episodes': []})

@staff_member_required
def delete_episode(request, episode_id):
    """Elimina un episodio y todos sus frames (archivos incluidos)"""
    episode = get_object_or_404(Episode, id=episode_id)
    season = episode.season
    episode_num = episode.episode_number
    title = episode.title
    
    episode.delete()  
    
    messages.success(request, f'Episodio "S{season}E{episode_num} - {title}" eliminado correctamente.')
    return redirect('episode_list')

@staff_member_required
def episode_list(request):
    """Lista todos los episodios para administrar"""
    episodes = Episode.objects.all().order_by('season', 'episode_number')
    return render(request, 'core/episode_list.html', {'episodes': episodes})

@staff_member_required
def edit_episode(request, episode_id):
    episode = get_object_or_404(Episode, id=episode_id)
    
    if request.method == 'POST':
        form = EpisodeEditForm(request.POST, request.FILES, instance=episode)
        if form.is_valid():
            form.save()
            messages.success(request, 'Episodio actualizado correctamente.')
            return redirect('episode_list')
    else:
        form = EpisodeEditForm(instance=episode)
    
    return render(request, 'core/edit_episode.html', {'form': form, 'episode': episode})

def test_tmdb_api(request):
    from .tmdb_utils import get_seasons, get_episodes
    import traceback
    
    result = {
        'api_key': settings.TMDB_API_KEY[:10] + '...',
        'seasons': [],
        'error': None
    }
    
    try:
        seasons = get_seasons()
        result['seasons'] = seasons
        result['seasons_count'] = len(seasons)
        
        if seasons:
            episodes = get_episodes(seasons[0]['number'])
            result['first_episodes'] = episodes[:3]
    except Exception as e:
        result['error'] = str(e)
        result['traceback'] = traceback.format_exc()
    
    return JsonResponse(result)


@staff_member_required
def user_list(request):
    """Lista todos los usuarios"""
    users = User.objects.all().order_by('-is_staff', 'username')
    
    
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'core/user_list.html', {
        'page_obj': page_obj,
        'total_users': users.count(),
        'admin_count': users.filter(is_staff=True).count(),
        'active_count': users.filter(is_active=True).count(),
    })

@staff_member_required
def user_create(request):
    """Crear un nuevo usuario """
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f' Usuario "{user.username}" creado exitosamente.')
            return redirect('user_list')
        else:
            messages.error(request, ' Error en el formulario. Revisa los datos.')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'core/user_form.html', {
        'form': form,
        'title': 'Crear Usuario',
        'button_text': 'Crear Usuario'
    })

@staff_member_required
def user_edit(request, user_id):
    """Editar un usuario existente (admin puede hacer admins)"""
    user = get_object_or_404(User, id=user_id)
    
    
    if user == request.user:
        messages.warning(request, ' No puedes editar tu propio usuario desde aquí. Usa el panel de administración.')
        return redirect('user_list')
    
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f' Usuario "{user.username}" actualizado correctamente.')
            return redirect('user_list')
        else:
            messages.error(request, ' Error en el formulario. Revisa los datos.')
    else:
        form = CustomUserChangeForm(instance=user)
    
    return render(request, 'core/user_form.html', {
        'form': form,
        'title': f'Editar Usuario: {user.username}',
        'button_text': 'Guardar Cambios',
        'user_editing': user
    })

@staff_member_required
def user_delete(request, user_id):
    """Eliminar un usuario (solo admin)"""
    user = get_object_or_404(User, id=user_id)
    
    
    if user == request.user:
        messages.error(request, ' No puedes eliminar tu propio usuario.')
        return redirect('user_list')
    
    
    if user.is_staff and User.objects.filter(is_staff=True).count() <= 1:
        messages.error(request, ' No puedes eliminar al único administrador del sistema.')
        return redirect('user_list')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f' Usuario "{username}" eliminado permanentemente.')
        return redirect('user_list')
    
    return render(request, 'core/user_confirm_delete.html', {
        'user': user
    })

@staff_member_required
def user_toggle_active(request, user_id):
    """Activar/desactivar usuario (solo admin)"""
    user = get_object_or_404(User, id=user_id)
    
    if user == request.user:
        messages.error(request, ' No puedes desactivar tu propio usuario.')
        return redirect('user_list')
    
    user.is_active = not user.is_active
    user.save()
    
    status = "activado" if user.is_active else "desactivado"
    messages.success(request, f' Usuario "{user.username}" {status} correctamente.')
    return redirect('user_list')

@staff_member_required
def view_episode(request, episode_id):
    """Ver detalles de un episodio y sus frames"""
    episode = get_object_or_404(Episode, id=episode_id)
    frames = episode.frame_set.all().order_by('minute')
    
    return render(request, 'core/view_episode.html', {
        'episode': episode,
        'frames': frames
    })

# API

def api_episodes_list(request):
    """
    API pública: Lista todos los episodios en formato JSON
    GET /api/episodes/
    """
    episodes = Episode.objects.all().values(
        'id', 'title', 'season', 'episode_number', 'segment'
    )
    return JsonResponse(list(episodes), safe=False)


def api_episode_detail(request, episode_id):
    """
    API pública: Detalle de un episodio con sus frames
    GET /api/episodes/<id>/
    """
    try:
        episode = Episode.objects.get(id=episode_id)
        frames = episode.frame_set.all().values('id', 'minute', 'segment', 'hash')
        
        data = {
            'id': episode.id,
            'title': episode.title,
            'season': episode.season,
            'episode_number': episode.episode_number,
            'segment': episode.segment,
            'video_url': episode.video.url if episode.video else None,
            'frames': list(frames)
        }
        return JsonResponse(data)
    except Episode.DoesNotExist:
        return JsonResponse({'error': 'Episodio no encontrado'}, status=404)


def api_search_frame(request):
    """
    API pública: Buscar un frame por imagen o hash
    POST /api/search/
    
    Uso con imagen: 
        POST /api/search/ (multipart/form-data, campo 'image')
    
    Uso con hash:
        POST /api/search/ (application/json, body {"hash": "abc123..."})
    """
    import imagehash
    from PIL import Image
    import io
    
    try:
        user_hash = None
        
       
        if request.method == 'POST' and request.FILES.get('image'):
            uploaded = request.FILES['image']
            pil_img = Image.open(uploaded)
            user_hash = imagehash.phash(pil_img)
        
        
        elif request.method == 'POST' and request.content_type == 'application/json':
            import json
            data = json.loads(request.body)
            user_hash = imagehash.hex_to_hash(data.get('hash'))
        
        else:
            return JsonResponse({'error': 'Envia una imagen o un hash'}, status=400)
        
        
        best_frame = None
        best_distance = 64
        
        for frame in Frame.objects.all():
            frame_hash = imagehash.hex_to_hash(frame.hash)
            distance = user_hash - frame_hash
            if distance < best_distance:
                best_distance = distance
                best_frame = frame
        
        if best_frame:
            similarity = max(0, 100 - (best_distance / 64 * 100))
            return JsonResponse({
                'success': True,
                'frame_id': best_frame.id,
                'episode': best_frame.episode.title,
                'season': best_frame.episode.season,
                'episode_number': best_frame.episode.episode_number,
                'segment': best_frame.segment,
                'minute': best_frame.minute,
                'distance': best_distance,
                'similarity': round(similarity, 2),
                'image_url': best_frame.image.url if best_frame.image else None
            })
        else:
            return JsonResponse({'success': False, 'error': 'No se encontraron frames'}, status=404)
            
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


def api_stats(request):
    """
    API pública: Estadísticas del sistema
    GET /api/stats/
    """
    stats = {
        'total_episodes': Episode.objects.count(),
        'total_frames': Frame.objects.count(),
        'total_searches': Search.objects.count(),
        'total_feedback': Feedback.objects.count(),
        'seasons': list(Episode.objects.values_list('season', flat=True).distinct()),
    }
    return JsonResponse(stats)