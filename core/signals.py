import os
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Episode, Frame, UserProfile

# Señales existentes
@receiver(post_delete, sender=Episode)
def delete_episode_video(sender, instance, **kwargs):
    """Elimina el archivo de video cuando se borra el episodio"""
    if instance.video and os.path.isfile(instance.video.path):
        os.remove(instance.video.path)

@receiver(post_delete, sender=Frame)
def delete_frame_image(sender, instance, **kwargs):

    if instance.image and os.path.isfile(instance.image.path):
        os.remove(instance.image.path)

# senal para crear perfil de usuario automáticamente
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Crea un perfil automáticamente cuando se crea un nuevo usuario"""
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Guarda el perfil cuando se guarda el usuario"""
    instance.profile.save()