import requests
from django.conf import settings

SPONGEBOB_ID = 387
TMDB_BASE = "https://api.themoviedb.org/3"

# Mapeo completo de episodios con múltiples segmentos
EPISODE_SEGMENTS = {
    1: {  # Episodio 1
        'segments': ['Help Wanted', 'Reef Blower', 'Tea at the Treedome'],
        # Tiempos reales  ya que el episodio 1 tiene 3 segmentos con diferecia de duración
        # Segmento 1: 540 - 56 = 484 segundos 
        # Segmento 2: 709 - 540 = 169 segundos 
        # Segmento 3: 1371 - 709 = 662 segundos )
        'durations': [484, 169, 662],
        'intro_duration': 56,
        'display': '1 - Help Wanted / Reef Blower / Tea at the Treedome'
    },
    2: {
        'segments': ['Bubblestand', 'Ripped Pants'],
        'durations': [458, 458],  
        'intro_duration': 45,
        'display': '2 - Bubblestand / Ripped Pants'
    },
    3: {
        'segments': ['Jellyfishing', 'Plankton!'],
        'durations': [458, 458],
        'intro_duration': 45,
        'display': '3 - Jellyfishing / Plankton!'
    },
    4: {
        'segments': ['Naughty Nautical Neighbors', 'Boating School'],
        'durations': [458, 458],
        'intro_duration': 45,
        'display': '4 - Naughty Nautical Neighbors / Boating School'
    },
    5: {
        'segments': ['Pizza Delivery', 'Home Sweet Pineapple'],
        'durations': [458, 458],
        'intro_duration': 45,
        'display': '5 - Pizza Delivery / Home Sweet Pineapple'
    },
    
}

def get_segment_durations(season, episode_number):
    """Retorna duraciones y tiempo de introducción"""
    if season == 1 and episode_number in EPISODE_SEGMENTS:
        data = EPISODE_SEGMENTS[episode_number]
        return {
            'durations': data['durations'],
            'intro_duration': data.get('intro_duration', 0)
        }
    return None

def get_episodes(season_number):
    """Obtiene episodios incluyendo información de segmentos"""
    season = int(season_number)
    
    if season == 1:
        episodes = []
        for ep_num in range(1, 21):
            if ep_num in EPISODE_SEGMENTS:
                episodes.append({
                    'number': ep_num,
                    'title': EPISODE_SEGMENTS[ep_num]['display'],
                    'segments': EPISODE_SEGMENTS[ep_num]['segments'],
                    'has_multiple_segments': len(EPISODE_SEGMENTS[ep_num]['segments']) > 1
                })
            else:
                episodes.append({
                    'number': ep_num,
                    'title': f'Episodio {ep_num}',
                    'segments': [f'Segmento {ep_num}'],
                    'has_multiple_segments': False
                })
        return episodes
    
    # Para otras temporadas...
    if not settings.TMDB_API_KEY:
        return [{'number': i, 'title': f'Episodio {i}', 'segments': [f'Segmento {i}'], 'has_multiple_segments': False} for i in range(1, 21)]
    
    url = f"{TMDB_BASE}/tv/{SPONGEBOB_ID}/season/{season}?api_key={settings.TMDB_API_KEY}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        
        episodes = []
        for ep in data.get('episodes', []):
            episodes.append({
                'number': ep['episode_number'],
                'title': ep['name'],
                'segments': [ep['name']],
                'has_multiple_segments': False
            })
        return episodes
    except Exception as e:
        print(f"Error: {e}")
        return [{'number': i, 'title': f'Episodio {i}', 'segments': [f'Segmento {i}'], 'has_multiple_segments': False} for i in range(1, 21)]

def get_seasons():
    """Obtiene las temporadas desde TMDb"""
    if not settings.TMDB_API_KEY:
        return [{'number': i, 'episode_count': 20} for i in range(1, 6)]
    
    url = f"{TMDB_BASE}/tv/{SPONGEBOB_ID}?api_key={settings.TMDB_API_KEY}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        
        seasons = []
        for s in data.get('seasons', []):
            if s['season_number'] > 0:
                seasons.append({
                    'number': s['season_number'],
                    'episode_count': s['episode_count']
                })
        return seasons
    except Exception as e:
        print(f"Error: {e}")
        return [{'number': i, 'episode_count': 20} for i in range(1, 6)]