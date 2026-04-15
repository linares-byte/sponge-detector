from django.contrib import admin
from .models import Episode, Frame, Search, Feedback

class FrameInline(admin.TabularInline):
    """Muestra los frames dentro de la página del episodio"""
    model = Frame
    extra = 0  # No muestra filas vacías
    readonly_fields = ('minute', 'segment', 'image', 'hash')
    fields = ('minute', 'segment', 'image', 'hash')
    can_delete = True
    show_change_link = True
    max_num = 0  # No permite agregar nuevos desde aquí (se generan automáticamente)

@admin.register(Episode)
class EpisodeAdmin(admin.ModelAdmin):
    list_display = ('title', 'season', 'episode_number', 'segment', 'video_display', 'frames_count')
    list_filter = ('season', 'episode_number', 'segment')
    search_fields = ('title',)
    ordering = ('season', 'episode_number', 'segment')
    inlines = [FrameInline]
    
    fieldsets = (
        ('Información del Episodio', {
            'fields': ('title', 'season', 'episode_number', 'segment')
        }),
        ('Archivo de Video', {
            'fields': ('video',),
            'description': 'El video se usará para extraer frames automáticamente'
        }),
    )
    
    def video_display(self, obj):
        """Muestra un enlace al video en el listado"""
        if obj.video:
            return f'<a href="{obj.video.url}" target="_blank">🎬 Ver video</a>'
        return 'Sin video'
    video_display.allow_tags = True
    video_display.short_description = 'Video'
    
    def frames_count(self, obj):
        """Muestra cuántos frames tiene el episodio"""
        return obj.frame_set.count()
    frames_count.short_description = 'Frames'
    
    def delete_selected_episodes(self, request, queryset):
        """Acción personalizada para eliminar episodios seleccionados"""
        count = queryset.count()
        for episode in queryset:
            episode.delete()  # Las señales borrarán los archivos
        self.message_user(request, f'Se eliminaron {count} episodios y todos sus frames.')
    delete_selected_episodes.short_description = 'Eliminar episodios seleccionados'
    
    actions = [delete_selected_episodes]

@admin.register(Frame)
class FrameAdmin(admin.ModelAdmin):
    list_display = ('id', 'episode', 'segment', 'minute', 'hash_preview', 'image_preview')
    list_filter = ('episode__season', 'episode__episode_number', 'segment', 'minute')
    search_fields = ('episode__title', 'hash')
    readonly_fields = ('episode', 'minute', 'segment', 'hash', 'image_preview_large')
    
    def hash_preview(self, obj):
        """Muestra los primeros 10 caracteres del hash"""
        return obj.hash[:10] + '...' if len(obj.hash) > 10 else obj.hash
    hash_preview.short_description = 'Hash'
    
    def image_preview(self, obj):
        """Muestra una miniatura de la imagen"""
        if obj.image:
            return f'<img src="{obj.image.url}" width="50" height="50" style="object-fit: cover;" />'
        return 'Sin imagen'
    image_preview.allow_tags = True
    image_preview.short_description = 'Vista previa'
    
    def image_preview_large(self, obj):
        """Muestra la imagen más grande en la página de detalle"""
        if obj.image:
            return f'<img src="{obj.image.url}" width="300" />'
        return 'Sin imagen'
    image_preview_large.allow_tags = True
    image_preview_large.short_description = 'Imagen'

@admin.register(Search)
class SearchAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at', 'result_frame', 'distance', 'similarity_percent')
    list_filter = ('created_at', 'user')
    search_fields = ('user__username',)
    readonly_fields = ('user', 'uploaded_image', 'result_frame', 'distance', 'created_at')
    
    def similarity_percent(self, obj):
        """Calcula el porcentaje de similitud basado en la distancia"""
        if obj.distance is not None:
            similarity = max(0, 100 - (obj.distance / 64 * 100))
            return f'{similarity:.1f}%'
        return 'N/A'
    similarity_percent.short_description = 'Similitud'

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('search', 'is_correct', 'search_user', 'search_date')
    list_filter = ('is_correct', 'search__created_at')
    search_fields = ('search__user__username',)
    readonly_fields = ('search', 'is_correct')
    
    def search_user(self, obj):
        """Muestra el usuario de la búsqueda relacionada"""
        return obj.search.user.username
    search_user.short_description = 'Usuario'
    
    def search_date(self, obj):
        """Muestra la fecha de la búsqueda relacionada"""
        return obj.search.created_at
    search_date.short_description = 'Fecha'