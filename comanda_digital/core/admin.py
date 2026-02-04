from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.contrib import admin
from .models import Profile, Product, Order, OrderItem, Payment
from django.utils.translation import gettext_lazy as _

class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Perfil'
    fk_name = 'user'

class CustomUserAdmin(UserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_user_type', 'is_staff')
    list_filter = ('profile__user_type', 'is_staff', 'is_superuser', 'is_active')
    
    def get_user_type(self, obj):
        try:
            return obj.profile.get_user_type_display()
        except Profile.DoesNotExist:
            return 'N/A'
    get_user_type.short_description = 'Tipo de Usuário'
    
    def get_inline_instances(self, request, obj=None):
        if not obj:
            return list()
        return super(CustomUserAdmin, self).get_inline_instances(request, obj)

# Desregistrar e registrar novamente o UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'category', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'description')
    list_editable = ('price', 'is_active')
    fieldsets = (
        (None, {
            'fields': ('name', 'price', 'category', 'is_active')
        }),
        ('Descrição', {
            'fields': ('description',),
            'classes': ('collapse',)
        }),
    )

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('subtotal', 'created_at')
    can_delete = False
    
    def has_add_permission(self, request, obj):
        # Só permite adicionar itens se a comanda estiver aberta
        if obj and obj.status == 'fechada':
            return False
        return super().has_add_permission(request, obj)
    
    def has_delete_permission(self, request, obj=None):
        # Só permite deletar se a comanda estiver aberta
        if obj and obj.status == 'fechada':
            return False
        return super().has_delete_permission(request, obj)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'table_number', 'customer_name', 'status', 'waiter', 'total', 'created_at')
    list_filter = ('status', 'created_at', 'waiter')
    search_fields = ('table_number', 'customer_name', 'waiter__username')
    readonly_fields = ('total', 'created_at', 'updated_at', 'closed_at')
    inlines = [OrderItemInline]
    fieldsets = (
        ('Informações da Comanda', {
            'fields': ('table_number', 'customer_name', 'status', 'waiter')
        }),
        ('Valores e Datas', {
            'fields': ('total', 'created_at', 'updated_at', 'closed_at')
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        if obj and obj.status == 'fechada':
            # Se a comanda está fechada, todos os campos são readonly
            return [field.name for field in obj._meta.fields]
        return super().get_readonly_fields(request, obj)

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'method', 'amount', 'cashier', 'created_at')
    list_filter = ('method', 'created_at')
    search_fields = ('order__table_number', 'order__customer_name', 'cashier__username')
    readonly_fields = ('created_at', 'amount')
    
    def has_add_permission(self, request):
        # Pagamentos são criados apenas pelo sistema, não pelo admin
        return False