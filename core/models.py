from django.db import models
from django.contrib.auth.models import User

class Episode(models.Model):
    title = models.CharField(max_length=200)
    season = models.IntegerField()
    episode_number = models.IntegerField()
    segment = models.IntegerField(default=1)  
    video = models.FileField(upload_to='videos/')

    class Meta:
        unique_together = ('season', 'episode_number', 'segment')  

    def __str__(self):
        if self.segment > 1:
            return f"S{self.season}E{self.episode_number} (Seg{self.segment}) - {self.title}"
        return f"S{self.season}E{self.episode_number} - {self.title}"

class Frame(models.Model):
    episode = models.ForeignKey(Episode, on_delete=models.CASCADE)
    minute = models.FloatField()
    segment = models.IntegerField(default=1)  
    image = models.ImageField(upload_to='frames/')
    hash = models.CharField(max_length=64)

    def __str__(self):
        return f"{self.episode} @ {self.minute} min (Seg{self.segment})"

class Search(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_image = models.ImageField(upload_to='searches/')
    result_frame = models.ForeignKey(Frame, on_delete=models.SET_NULL, null=True)
    distance = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.created_at}"

class Feedback(models.Model):
    search = models.OneToOneField(Search, on_delete=models.CASCADE)
    is_correct = models.BooleanField()

    def __str__(self):
        return f"Correcto: {self.is_correct} para búsqueda {self.search.id}"
    
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, max_length=500)
    
    
    def __str__(self):
        return f"Perfil de {self.user.username}"