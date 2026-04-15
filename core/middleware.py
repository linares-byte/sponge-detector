from django.shortcuts import redirect
from django.urls import reverse
from django.conf import settings

class LoginRequiredMiddleware:
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        
        public_paths = [
            '/login/',
            '/logout/',
            '/register/',
            '/admin/',
            '/admin/login/',
            '/static/',
            '/media/',
            '/test-api/',
            '/api/',
        ]
        
        
        current_path = request.path
        is_public = any(current_path.startswith(p) for p in public_paths)
        
        
        if not request.user.is_authenticated and not is_public:
            return redirect('login')
        
        return self.get_response(request)


class AdminRequiredMiddleware:
    """
    Protege rutas que requieren ser administrador
    """
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        
        if request.user.is_authenticated:
           
            admin_protected_paths = [
                '/upload/',
                '/episodes/',
                '/users/',
            ]
            
            is_admin_route = any(request.path.startswith(p) for p in admin_protected_paths)
            
           
            if is_admin_route and not request.user.is_staff:
                return redirect('home')
        
        return self.get_response(request)


class SecurityHeadersMiddleware:
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Headers de seguridad básicos
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Solo en producción, habilitar HSTS
        if not settings.DEBUG:
            response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        
        return response