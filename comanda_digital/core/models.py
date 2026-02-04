from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator

class Profile(models.Model):
    USER_TYPE_CHOICES = (
        ('garcom', 'Garçom'),
        ('caixa', 'Caixa'),
        ('admin', 'Administrador'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, unique=True)  # Garantir único
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_user_type_display()}"
    
    class Meta:
        verbose_name = 'Perfil'
        verbose_name_plural = 'Perfis'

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
    
    # No modelo Order, adicione este método de classe
@classmethod
def get_ticket_medio(cls, date=None):
    """Calcula o ticket médio para uma data específica ou para hoje"""
    if date is None:
        date = timezone.now().date()
    
    orders = cls.objects.filter(
        status='fechada',
        closed_at__date=date
    )
    
    total = orders.aggregate(total=Sum('total'))['total'] or 0
    count = orders.count()
    
    if count > 0:
        return total / count
    return 0