import cv2
import imagehash
from PIL import Image
import os
from django.core.files.base import ContentFile
from django.core.files import File
from .models import Frame, Episode
from django.conf import settings

def extract_frames_from_video(episode_id, video_path, segment_config=None, interval_seconds=10):
    
    episode = Episode.objects.get(id=episode_id)
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    total_duration = total_frames / fps
    
   
    intro_duration = 0
    segment_durations = [total_duration]
    
    if segment_config:
        intro_duration = segment_config.get('intro_duration', 0)
        segment_durations = segment_config.get('durations', [total_duration])
    
    print(f"Video: {total_duration:.2f} segundos")
    print(f"Intro a saltar: {intro_duration:.2f} segundos")
    print(f"Segmentos: {len(segment_durations)}")
    print(f"Duración por segmento: {segment_durations}")
    
    frame_interval = int(fps * interval_seconds)
    
   
    intro_frames = int(fps * intro_duration)
    cap.set(cv2.CAP_PROP_POS_FRAMES, intro_frames)
    frame_count = intro_frames
    current_time = intro_duration
    
    saved = 0
    current_segment = 0
    segment_start_time = 0  
    frames_per_segment = {}
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        
        if current_segment < len(segment_durations):
            segment_end_time = segment_durations[current_segment]
            
            if current_time - segment_start_time >= segment_end_time:
                print(f"Segmento {current_segment + 1} completado en {current_time:.2f}s")
                current_segment += 1
                segment_start_time = current_time
                
                if current_segment >= len(segment_durations):
                    print("Todos los segmentos procesados")
                    break
        
        
        if frame_count % frame_interval == 0 and current_segment < len(segment_durations):
            
            time_in_segment = current_time - segment_start_time
            
            if time_in_segment <= segment_durations[current_segment]:
                pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                phash = str(imagehash.phash(pil_img))
                
                segment_number = current_segment + 1
                minute_in_segment = time_in_segment / 60.0
                
                
                segment_episode, created = Episode.objects.get_or_create(
                    season=episode.season,
                    episode_number=episode.episode_number,
                    segment=segment_number,
                    defaults={
                        'title': f"{episode.title} (Seg{segment_number})",
                        'video': episode.video
                    }
                )
                
               
                filename = f"ep{segment_episode.id}_seg{segment_number}_min{minute_in_segment:.2f}.jpg"
                path = os.path.join('frames', filename)
                full_path = os.path.join(settings.MEDIA_ROOT, path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                cv2.imwrite(full_path, frame)
                
                Frame.objects.create(
                    episode=segment_episode,
                    minute=round(minute_in_segment, 2),
                    segment=segment_number,
                    image=path,
                    hash=phash
                )
                
                frames_per_segment[segment_number] = frames_per_segment.get(segment_number, 0) + 1
                saved += 1
                print(f"Frame {saved}: Seg{segment_number} @ {minute_in_segment:.2f} min")
        
        frame_count += 1
        current_time += 1.0 / fps
        
       
        if frame_count % 1000 == 0:
            progress = ((current_time - intro_duration) / (total_duration - intro_duration)) * 100
            print(f"Progreso: {progress:.1f}%")
    
    cap.release()
    
    print(f"\n Extracción completada: {saved} frames totales")
    print(f"Frames por segmento: {frames_per_segment}")
    
    return frames_per_segment