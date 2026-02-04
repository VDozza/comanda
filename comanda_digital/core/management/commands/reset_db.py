from django.core.management.base import BaseCommand
from django.db import connection
from django.core.management import call_command
import os

class Command(BaseCommand):
    help = 'Reseta o banco de dados e cria dados iniciais'

    def handle(self, *args, **options):
        self.stdout.write('Resetando o banco de dados...')
        
        # Remover o banco de dados
        db_path = 'db.sqlite3'
        if os.path.exists(db_path):
            os.remove(db_path)
            self.stdout.write(self.style.SUCCESS('Banco de dados removido'))
        
        # Remover migrações
        migrations_dir = 'core/migrations'
        for file in os.listdir(migrations_dir):
            if file.endswith('.py') and file != '__init__.py':
                os.remove(os.path.join(migrations_dir, file))
        
        # Criar migrações
        call_command('makemigrations')
        self.stdout.write(self.style.SUCCESS('Migrações criadas'))
        
        # Aplicar migrações
        call_command('migrate')
        self.stdout.write(self.style.SUCCESS('Migrações aplicadas'))
        
        # Criar superusuário
        from django.contrib.auth.models import User
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123'
            )
            self.stdout.write(self.style.SUCCESS('Superusuário criado: admin/admin123'))
        
        # Criar dados iniciais
        self.create_initial_data()
        
        self.stdout.write(self.style.SUCCESS('Banco de dados resetado com sucesso!'))

    def create_initial_data(self):
        from django.contrib.auth.models import User
        from core.models import Profile, Product
        
        # Usuários de exemplo
        users_data = [
            {'username': 'garcom1', 'password': 'garcom123', 'user_type': 'garcom'},
            {'username': 'garcom2', 'password': 'garcom123', 'user_type': 'garcom'},
            {'username': 'caixa1', 'password': 'caixa123', 'user_type': 'caixa'},
        ]
        
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={'is_staff': True}
            )
            if created:
                user.set_password(user_data['password'])
                user.save()
            
            # Atualizar ou criar perfil
            Profile.objects.update_or_create(
                user=user,
                defaults={'user_type': user_data['user_type']}
            )
        
        # Produtos de exemplo
        products_data = [
            {'name': 'Espetinho de Carne', 'price': 8.00, 'category': 'espetinho'},
            {'name': 'Espetinho de Frango', 'price': 7.00, 'category': 'espetinho'},
            {'name': 'Espetinho de Coração', 'price': 9.00, 'category': 'espetinho'},
            {'name': 'Espetinho Misto', 'price': 10.00, 'category': 'espetinho'},
            {'name': 'Coca-Cola Lata', 'price': 5.00, 'category': 'bebida'},
            {'name': 'Água Mineral', 'price': 3.00, 'category': 'bebida'},
            {'name': 'Suco Natural', 'price': 6.00, 'category': 'bebida'},
            {'name': 'Refrigerante 2L', 'price': 10.00, 'category': 'bebida'},
            {'name': 'Queijo Coalho', 'price': 4.00, 'category': 'adicional'},
            {'name': 'Farofa', 'price': 2.00, 'category': 'adicional'},
            {'name': 'Vinagrete', 'price': 1.50, 'category': 'adicional'},
            {'name': 'Pão de Alho', 'price': 3.00, 'category': 'adicional'},
        ]
        
        for product_data in products_data:
            Product.objects.update_or_create(
                name=product_data['name'],
                defaults=product_data
            )
        
        self.stdout.write(self.style.SUCCESS('Dados iniciais criados'))