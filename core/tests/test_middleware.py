from django.test import TestCase, RequestFactory
from django.contrib.auth.models import User, AnonymousUser
from django.urls import reverse
from core.middleware import LoginRequiredMiddleware, AdminRequiredMiddleware

class MiddlewareTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.admin = User.objects.create_superuser(
            username='admin',
            password='adminpass123'
        )
    
    def test_public_paths_access(self):
        """Verificar que las rutas públicas son accesibles sin login"""
        public_paths = ['/login/', '/register/', '/admin/']
        
        for path in public_paths:
            request = self.factory.get(path)
            # CORRECCIÓN: Usar AnonymousUser en lugar de None
            request.user = AnonymousUser()
            
            middleware = LoginRequiredMiddleware(lambda req: None)
            response = middleware(request)
            
            # No debería redirigir
            self.assertIsNone(response, f"La ruta {path} debería ser pública")
    
    def test_protected_paths_redirect(self):
        """Verificar que rutas protegidas redirigen al login"""
        protected_paths = ['/search/', '/feedback/1/true/']
        
        for path in protected_paths:
            request = self.factory.get(path)
            # CORRECCIÓN: Usar AnonymousUser en lugar de None
            request.user = AnonymousUser()
            
            middleware = LoginRequiredMiddleware(lambda req: None)
            response = middleware(request)
            
            # Debería redirigir al login
            self.assertEqual(response.status_code, 302, 
                f"La ruta {path} debería redirigir (302)")
            self.assertEqual(response.url, reverse('login'),
                f"Debería redirigir a {reverse('login')}")
    
    def test_protected_paths_with_login(self):
        """Verificar que usuarios autenticados pueden acceder a rutas protegidas"""
        protected_paths = ['/search/', '/feedback/1/true/']
        
        for path in protected_paths:
            request = self.factory.get(path)
            request.user = self.user  # Usuario autenticado
            
            middleware = LoginRequiredMiddleware(lambda req: None)
            response = middleware(request)
            
            # No debería redirigir
            self.assertIsNone(response,
                f"Usuario autenticado debería acceder a {path}")
    
    def test_admin_paths_with_normal_user(self):
        """Verificar que usuarios normales no acceden a rutas admin"""
        admin_paths = ['/upload/', '/episodes/', '/users/']
        
        for path in admin_paths:
            request = self.factory.get(path)
            request.user = self.user  # Usuario normal no admin
            
            middleware = AdminRequiredMiddleware(lambda req: None)
            response = middleware(request)
            
            # Debería redirigir al home
            self.assertEqual(response.status_code, 302)
            self.assertEqual(response.url, reverse('home'))
    
    def test_admin_paths_with_admin(self):
        """Verificar que administradores acceden a rutas admin"""
        admin_paths = ['/upload/', '/episodes/', '/users/']
        
        for path in admin_paths:
            request = self.factory.get(path)
            request.user = self.admin  # Usuario admin
            
            middleware = AdminRequiredMiddleware(lambda req: None)
            response = middleware(request)
            
            # No debería redirigir
            self.assertIsNone(response)
    
    def test_home_page_is_public(self):
        """Verificar que la página principal es pública"""
        request = self.factory.get('/')
        request.user = AnonymousUser()
        
        middleware = LoginRequiredMiddleware(lambda req: None)
        response = middleware(request)
        
        self.assertIsNone(response, "La página principal debería ser pública")