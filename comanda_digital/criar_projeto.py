import os
import sys

def criar_estrutura_completa():
    """Cria toda a estrutura de pastas e arquivos do projeto Django"""
    
    print("="*60)
    print("CRIADOR DE PROJETO: COMANDA DIGITAL DJANGO")
    print("="*60 + "\n")
    
    # Verificar se está em pasta vazia
    if os.path.exists("manage.py"):
        print("❌ ERRO: Já existe um projeto Django aqui!")
        print("Execute este script em uma pasta vazia.")
        input("Pressione Enter para sair...")
        return
    
    # Estrutura de pastas
    pastas = [
        'comanda_digital',
        'core',
        'core/migrations',
        'templates',
        'templates/registration',
        'templates/core',
        'static',
        'static/css',
        'static/js',
        'static/images',
        'media',
    ]
    
    print("📁 Criando pastas...")
    for pasta in pastas:
        os.makedirs(pasta, exist_ok=True)
        print(f"   ✓ {pasta}")
    
    # Criar arquivos com conteúdo REAL (não vazios)
    print("\n📄 Criando arquivos...")
    
    # 1. manage.py
    with open('manage.py', 'w', encoding='utf-8') as f:
        f.write("""#!/usr/bin/env python
\"\"\"Django's command-line utility for administrative tasks.\"\"\"
import os
import sys

def main():
    \"\"\"Run administrative tasks.\"\"\"
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'comanda_digital.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            \"Couldn't import Django. Are you sure it's installed and \" \\
            \"available on your PYTHONPATH environment variable? Did you \" \\
            \"forget to activate a virtual environment?\"
        ) from exc
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
""")
    print("   ✓ manage.py")
    
    # 2. requirements.txt
    with open('requirements.txt', 'w', encoding='utf-8') as f:
        f.write("""Django==4.2.0
pillow==9.5.0
""")
    print("   ✓ requirements.txt")
    
    # 3. __init__.py files
    for init_file in ['comanda_digital/__init__.py', 'core/__init__.py']:
        with open(init_file, 'w', encoding='utf-8') as f:
            f.write("")
    print("   ✓ Arquivos __init__.py")
    
    # 4. Arquivos do projeto Django
    arquivos_conteudo = {
        'comanda_digital/settings.py': """from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-sua-chave-secreta-aqui-12345'
DEBUG = True
ALLOWED_HOSTS = []
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',
]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
ROOT_URLCONF = 'comanda_digital.urls'
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
WSGI_APPLICATION = 'comanda_digital.wsgi.application'
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'
""",
        
        'comanda_digital/urls.py': """from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
""",
        
        'comanda_digital/wsgi.py': """import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'comanda_digital.settings')
application = get_wsgi_application()
""",
        
        'comanda_digital/asgi.py': """import os
from django.core.asgi import get_asgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'comanda_digital.settings')
application = get_asgi_application()
""",
        
        'core/apps.py': """from django.apps import AppConfig

class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
    
    def ready(self):
        import core.signals
""",
        
        'core/models.py': """from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator

class Profile(models.Model):
    USER_TYPE_CHOICES = (
        ('garcom', 'Garçom'),
        ('caixa', 'Caixa'),
        ('admin', 'Administrador'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_user_type_display()}"

class Product(models.Model):
    CATEGORY_CHOICES = (
        ('espetinho', 'Espetinho'),
        ('bebida', 'Bebida'),
        ('adicional', 'Adicional'),
    )
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['category', 'name']
    
    def __str__(self):
        return f"{self.name} - R${self.price}"

class Order(models.Model):
    STATUS_CHOICES = (
        ('aberta', 'Aberta'),
        ('fechada', 'Fechada'),
    )
    table_number = models.CharField(max_length=50, blank=True, null=True)
    customer_name = models.CharField(max_length=200, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='aberta')
    waiter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='orders_waiter')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        identifier = self.table_number or self.customer_name or f"Comanda #{self.id}"
        return f"{identifier} - {self.get_status_display()}"
    
    def calculate_total(self):
        total = sum(item.subtotal for item in self.order_items.all())
        self.total = total
        self.save()
        return total

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    observation = models.TextField(blank=True, null=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.product.name} x{self.quantity}"
    
    def save(self, *args, **kwargs):
        self.subtotal = self.product.price * self.quantity
        super().save(*args, **kwargs)
        self.order.calculate_total()
    
    def delete(self, *args, **kwargs):
        order = self.order
        super().delete(*args, **kwargs)
        if order.status == 'aberta':
            order.calculate_total()

class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = (
        ('dinheiro', 'Dinheiro'),
        ('pix', 'PIX'),
        ('cartao_credito', 'Cartão de Crédito'),
        ('cartao_debito', 'Cartão de Débito'),
    )
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    cashier = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='payments_made')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Pagamento {self.order} - {self.get_method_display()}"
""",
    }
    
    for caminho, conteudo in arquivos_conteudo.items():
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write(conteudo)
        print(f"   ✓ {caminho}")
    
    print("\n✅ Estrutura básica criada com sucesso!")
    print("\n" + "="*60)
    print("PRÓXIMOS PASSOS:")
    print("="*60)
    print("""
1. Configure ambiente virtual:
   python -m venv venv
   
2. Ative o ambiente virtual:
   Windows: venv\\Scripts\\activate
   Linux/Mac: source venv/bin/activate
   
3. Instale dependências:
   pip install -r requirements.txt
   
4. Execute migrações:
   python manage.py makemigrations
   python manage.py migrate
   
5. Crie um superusuário:
   python manage.py createsuperuser
   
6. Execute o servidor:
   python manage.py runserver
   
7. Acesse no navegador:
   http://localhost:8000
    """)
    
    input("\nPressione Enter para finalizar...")

if __name__ == "__main__":
    criar_estrutura_completa()