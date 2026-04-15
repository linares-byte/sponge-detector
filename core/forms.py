from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import Episode

# ========== FORMULARIOS DE USUARIO ==========

class CustomUserCreationForm(UserCreationForm):
    """Formulario para registrar nuevos usuarios (con email)"""
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Contraseña')
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Confirmar contraseña')
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Este email ya está registrado')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class CustomUserChangeForm(UserChangeForm):
    """Formulario para editar usuarios (admin)"""
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'required': False}), required=False, help_text="Deja vacío para no cambiar la contraseña")
    is_staff = forms.BooleanField(required=False, label='Es administrador', help_text='Los administradores pueden acceder al panel de admin y gestionar usuarios')
    is_active = forms.BooleanField(required=False, label='Activo', help_text='Desmarcar para desactivar la cuenta')
    
    class Meta:
        model = User
        fields = ('username', 'email', 'is_staff', 'is_active', 'password')
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Este email ya está registrado')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user

#========== FORMULARIOS DE EPISODIO ==========

class EpisodeForm(forms.ModelForm):
    season = forms.ChoiceField(choices=[], required=True)
    episode_number = forms.ChoiceField(choices=[], required=True)
    title = forms.CharField(widget=forms.TextInput(attrs={'readonly': 'readonly'}))

    class Meta:
        model = Episode
        fields = ['season', 'episode_number', 'title', 'video']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        from .tmdb_utils import get_seasons
        seasons = get_seasons()
        self.fields['season'].choices = [(s['number'], f"Temporada {s['number']}") for s in seasons]
        self.fields['episode_number'].choices = []  # se llenarán con JS

class EpisodeEditForm(forms.ModelForm):
    """Formulario para editar episodios existentes"""
    class Meta:
        model = Episode
        fields = ['title', 'season', 'episode_number', 'video']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['video'].required = False  
        self.fields['video'].help_text = "Deja vacío para mantener el video actual"