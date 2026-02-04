from django.urls import path
from . import views

urlpatterns = [
    # Página inicial baseada no tipo de usuário
    path('', views.dashboard, name='dashboard'),
    
    # Dashboards
    path('garcom/', views.dashboard_garcom, name='dashboard_garcom'),
    path('caixa/', views.dashboard_caixa, name='dashboard_caixa'),
    
    # Comandas
    path('comandas/nova/', views.order_create, name='order_create'),
    path('comandas/<int:pk>/', views.order_detail, name='order_detail'),
    path('comandas/<int:pk>/fechar/', views.fechar_comanda, name='fechar_comanda'),
    path('itens/<int:pk>/remover/', views.order_item_delete, name='order_item_delete'),
    
    # Produtos
    path('produtos/', views.product_list, name='product_list'),
    path('produtos/novo/', views.product_create, name='product_create'),
    path('produtos/<int:pk>/editar/', views.product_edit, name='product_edit'),
    path('produtos/<int:pk>/toggle/', views.product_toggle, name='product_toggle'),
    
    # Funcionalidades extras
    path('minhas-comandas/', views.minhas_comandas, name='minhas_comandas'),
    path('historico-detalhado/', views.historico_detalhado, name='historico_detalhado'),
    path('minha-conta/', views.minha_conta, name='minha_conta'),
    path('relatorios/', views.relatorios, name='relatorios'),
    path('gerenciar-usuarios/', views.gerenciar_usuarios, name='gerenciar_usuarios'),
    
    # AJAX endpoints
    path('api/open-orders-count/', views.get_open_orders_count, name='open_orders_count'),
    path('api/dashboard-data/', views.dashboard_data, name='dashboard_data'),
    path('comanda-rapida/', views.quick_add_order, name='quick_add_order'),
    path('comandas/<int:order_id>/add-item/', views.add_item_ajax, name='add_item_ajax'),
    path('itens/<int:item_id>/remover-ajax/', views.remove_item_ajax, name='remove_item_ajax'),
]