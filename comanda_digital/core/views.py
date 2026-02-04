from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum
from django.utils import timezone
from .models import Order, OrderItem, Product, Payment, Profile
from .forms import OrderForm, OrderItemForm, ProductForm, PaymentForm

# Decorador para verificar tipo de usuário
def check_user_type(user_type):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            
            try:
                profile = request.user.profile
                if profile.user_type in user_type:
                    return view_func(request, *args, **kwargs)
                else:
                    messages.error(request, 'Você não tem permissão para acessar esta página.')
                    return redirect('dashboard')
            except Profile.DoesNotExist:
                messages.error(request, 'Perfil não encontrado.')
                return redirect('login')
        return wrapper
    return decorator

# Views principais
@login_required
def dashboard(request):
    try:
        profile = request.user.profile
        if profile.user_type == 'garcom':
            return redirect('dashboard_garcom')
        elif profile.user_type == 'caixa':
            return redirect('dashboard_caixa')
        elif profile.user_type == 'admin':
            return redirect('product_list')
    except Profile.DoesNotExist:
        messages.error(request, 'Perfil não encontrado.')
        return redirect('login')

@login_required
@check_user_type(['garcom'])
def dashboard_garcom(request):
    open_orders = Order.objects.filter(status='aberta').order_by('-created_at')
    
    today = timezone.now().date()
    my_orders_today = Order.objects.filter(
        waiter=request.user,
        created_at__date=today
    ).count()
    
    context = {
        'open_orders': open_orders,
        'my_orders_today': my_orders_today,
        'user_type': 'garcom'
    }
    
    return render(request, 'core/dashboard_garcom.html', context)

@login_required
@check_user_type(['caixa'])
def dashboard_caixa(request):
    open_orders = Order.objects.filter(status='aberta').order_by('-created_at')
    
    today = timezone.now().date()
    
    # Comandas fechadas hoje
    closed_today = Order.objects.filter(
        status='fechada',
        closed_at__date=today
    ).order_by('-closed_at')
    
    # Estatísticas de hoje
    total_today = closed_today.aggregate(total=Sum('total'))['total'] or 0
    comandas_hoje = closed_today.count()
    
    # Por forma de pagamento hoje
    pagamentos_hoje = {}
    for order in closed_today:
        if order.payment:
            metodo = order.payment.get_method_display()
            pagamentos_hoje[metodo] = pagamentos_hoje.get(metodo, 0) + float(order.total)
    
    context = {
        'open_orders': open_orders,
        'closed_orders': closed_today[:10],  # Apenas as 10 mais recentes
        'total_today': total_today,
        'comandas_hoje': comandas_hoje,
        'pagamentos_hoje': pagamentos_hoje,
        'today': today,
        'user_type': 'caixa'
    }
    
    return render(request, 'core/dashboard_caixa.html', context)

@login_required
@check_user_type(['garcom'])
def order_create(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.waiter = request.user
            order.save()
            messages.success(request, 'Comanda criada com sucesso!')
            return redirect('order_detail', pk=order.pk)
    else:
        form = OrderForm()
    
    return render(request, 'core/comanda_form.html', {
        'form': form,
        'title': 'Nova Comanda',
        'user_type': 'garcom'
    })

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    profile = request.user.profile
    
    if order.status == 'fechada' and profile.user_type == 'garcom':
        messages.error(request, 'Esta comanda está fechada e não pode ser editada.')
        return redirect('dashboard_garcom')
    
    if request.method == 'POST' and profile.user_type == 'garcom' and order.status == 'aberta':
        form = OrderItemForm(request.POST)
        if form.is_valid():
            order_item = form.save(commit=False)
            order_item.order = order
            order_item.save()
            messages.success(request, 'Item adicionado com sucesso!')
            return redirect('order_detail', pk=order.pk)
    else:
        form = OrderItemForm()
    
    order_items = order.order_items.all()
    active_products = Product.objects.filter(is_active=True).order_by('category', 'name')
    
    context = {
        'order': order,
        'order_items': order_items,
        'form': form,
        'active_products': active_products,
        'user_type': profile.user_type
    }
    
    return render(request, 'core/comanda_detail.html', context)

@login_required
@check_user_type(['garcom'])
def order_item_delete(request, pk):
    order_item = get_object_or_404(OrderItem, pk=pk)
    order = order_item.order
    
    if order.status == 'aberta' and order.waiter == request.user:
        order_item.delete()
        messages.success(request, 'Item removido com sucesso!')
    else:
        messages.error(request, 'Não é possível remover este item.')
    
    return redirect('order_detail', pk=order.pk)

@login_required
@check_user_type(['caixa'])
def fechar_comanda(request, pk):
    order = get_object_or_404(Order, pk=pk)
    
    if order.status == 'fechada':
        messages.warning(request, 'Esta comanda já está fechada.')
        return redirect('dashboard_caixa')
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.order = order
            payment.amount = order.total
            payment.cashier = request.user
            payment.save()
            
            order.status = 'fechada'
            order.closed_at = timezone.now()
            order.save()
            
            messages.success(request, f'Comanda fechada com sucesso! Total: R${order.total:.2f}')
            return redirect('dashboard_caixa')
    else:
        form = PaymentForm()
    
    return render(request, 'core/fechar_comanda.html', {
        'order': order,
        'form': form,
        'user_type': 'caixa'
    })

@login_required
@check_user_type(['admin'])
def product_list(request):
    products = Product.objects.all()
    
    status = request.GET.get('status')
    category = request.GET.get('category')
    
    if status == 'active':
        products = products.filter(is_active=True)
    elif status == 'inactive':
        products = products.filter(is_active=False)
    
    if category and category != 'all':
        products = products.filter(category=category)
    
    return render(request, 'core/product_list.html', {
        'products': products,
        'user_type': 'admin'
    })

@login_required
@check_user_type(['admin'])
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Produto criado com sucesso!')
            return redirect('product_list')
    else:
        form = ProductForm()
    
    return render(request, 'core/product_form.html', {
        'form': form,
        'title': 'Novo Produto',
        'user_type': 'admin'
    })

@login_required
@check_user_type(['admin'])
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Produto atualizado com sucesso!')
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'core/product_form.html', {
        'form': form,
        'title': 'Editar Produto',
        'user_type': 'admin'
    })

@login_required
@check_user_type(['admin'])
def product_toggle(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.is_active = not product.is_active
    product.save()
    
    status = "ativado" if product.is_active else "desativado"
    messages.success(request, f'Produto {status} com sucesso!')
    return redirect('product_list')

@login_required
def get_open_orders_count(request):
    if request.user.is_authenticated:
        count = Order.objects.filter(status='aberta').count()
        return JsonResponse({'count': count})
    return JsonResponse({'count': 0})

@login_required
@check_user_type(['caixa', 'admin'])
def historico_detalhado(request):
    """Histórico detalhado de comandas fechadas, agrupado por dia"""
    # Filtros
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    # Buscar comandas fechadas
    orders = Order.objects.filter(status='fechada').order_by('-closed_at')
    
    if start_date:
        orders = orders.filter(closed_at__date__gte=start_date)
    if end_date:
        orders = orders.filter(closed_at__date__lte=end_date)
    
    # Agrupar por dia
    orders_by_day = {}
    for order in orders:
        date_key = order.closed_at.date()
        if date_key not in orders_by_day:
            orders_by_day[date_key] = {
                'date': date_key,
                'orders': [],
                'total': 0,
                'count': 0,
                'payment_methods': {}
            }
        
        orders_by_day[date_key]['orders'].append(order)
        orders_by_day[date_key]['total'] += float(order.total)
        orders_by_day[date_key]['count'] += 1
        
        # Contabilizar formas de pagamento
        if order.payment:
            method = order.payment.get_method_display()
            orders_by_day[date_key]['payment_methods'][method] = \
                orders_by_day[date_key]['payment_methods'].get(method, 0) + float(order.total)
    
    # Converter para lista e ordenar por data
    days_list = []
    for date_key, day_data in orders_by_day.items():
        days_list.append({
            'date': day_data['date'],
            'orders': day_data['orders'],
            'total': day_data['total'],
            'count': day_data['count'],
            'payment_methods': day_data['payment_methods']
        })
    
    # Ordenar por data (mais recente primeiro)
    days_list.sort(key=lambda x: x['date'], reverse=True)
    
    # Estatísticas gerais
    total_vendido = sum(day['total'] for day in days_list)
    total_comandas = sum(day['count'] for day in days_list)
    
    context = {
        'days_list': days_list,
        'total_vendido': total_vendido,
        'total_comandas': total_comandas,
        'start_date': start_date,
        'end_date': end_date,
        'user_type': request.user.profile.user_type
    }
    
    return render(request, 'core/historico_detalhado.html', context)

@login_required
def minha_conta(request):
    profile = request.user.profile
    
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        
        messages.success(request, 'Informações atualizadas com sucesso!')
        return redirect('minha_conta')
    
    context = {
        'user': request.user,
        'profile': profile,
        'user_type': profile.user_type
    }
    
    return render(request, 'core/minha_conta.html', context)

@login_required
@check_user_type(['garcom', 'caixa', 'admin'])
def relatorios(request):
    profile = request.user.profile
    today = timezone.now().date()
    
    if profile.user_type == 'garcom':
        my_orders_today = Order.objects.filter(
            waiter=request.user,
            created_at__date=today,
            status='fechada'
        )
        
        total_vendido = my_orders_today.aggregate(total=Sum('total'))['total'] or 0
        comandas_fechadas = my_orders_today.count()
        
        context = {
            'user_type': 'garcom',
            'total_vendido': total_vendido,
            'comandas_fechadas': comandas_fechadas,
            'date': today
        }
        
    elif profile.user_type == 'caixa':
        orders_today = Order.objects.filter(
            closed_at__date=today,
            status='fechada'
        )
        
        total_vendido = orders_today.aggregate(total=Sum('total'))['total'] or 0
        comandas_fechadas = orders_today.count()
        
        context = {
            'user_type': 'caixa',
            'total_vendido': total_vendido,
            'comandas_fechadas': comandas_fechadas,
            'date': today
        }
        
    else:
        orders_today = Order.objects.filter(
            closed_at__date=today,
            status='fechada'
        )
        
        total_vendido = orders_today.aggregate(total=Sum('total'))['total'] or 0
        comandas_fechadas = orders_today.count()
        
        context = {
            'user_type': 'admin',
            'total_vendido': total_vendido,
            'comandas_fechadas': comandas_fechadas,
            'date': today
        }
    
    return render(request, 'core/relatorios.html', context)

@login_required
@check_user_type(['garcom'])
def minhas_comandas(request):
    profile = request.user.profile
    orders = Order.objects.filter(waiter=request.user).order_by('-created_at')
    
    status = request.GET.get('status')
    if status == 'aberta':
        orders = orders.filter(status='aberta')
    elif status == 'fechada':
        orders = orders.filter(status='fechada')
    
    total_vendas = orders.filter(status='fechada').aggregate(total=Sum('total'))['total'] or 0
    
    context = {
        'orders': orders,
        'total_vendas': total_vendas,
        'user_type': profile.user_type
    }
    
    return render(request, 'core/minhas_comandas.html', context)

@login_required
@check_user_type(['admin'])
def gerenciar_usuarios(request):
    from django.contrib.auth.models import User
    users = User.objects.all().select_related('profile')
    
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        new_type = request.POST.get('user_type')
        
        if user_id and new_type:
            try:
                user = User.objects.get(id=user_id)
                profile, created = Profile.objects.get_or_create(user=user)
                profile.user_type = new_type
                profile.save()
                messages.success(request, f'Tipo de usuário alterado para {user.username}')
            except User.DoesNotExist:
                messages.error(request, 'Usuário não encontrado')
        
        return redirect('gerenciar_usuarios')
    
    context = {
        'users': users,
        'user_type': 'admin'
    }
    
    return render(request, 'core/gerenciar_usuarios.html', context)

@login_required
@check_user_type(['garcom'])
def quick_add_order(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.waiter = request.user
            order.save()
            
            product_id = request.POST.get('product_id')
            quantity = request.POST.get('quantity', 1)
            
            if product_id:
                try:
                    product = Product.objects.get(id=product_id, is_active=True)
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        subtotal=product.price * int(quantity)
                    )
                    order.calculate_total()
                except Product.DoesNotExist:
                    pass
            
            messages.success(request, 'Comanda criada com sucesso!')
            return JsonResponse({'success': True, 'order_id': order.id})
        else:
            return JsonResponse({'success': False, 'errors': form.errors})
    
    active_products = Product.objects.filter(is_active=True).order_by('category', 'name')
    
    return render(request, 'core/quick_add_order.html', {
        'active_products': active_products,
        'user_type': 'garcom'
    })

@login_required
@check_user_type(['garcom'])
def add_item_ajax(request, order_id):
    if request.method == 'POST':
        try:
            order = Order.objects.get(id=order_id, status='aberta')
            
            product_id = request.POST.get('product_id')
            quantity = request.POST.get('quantity', 1)
            observation = request.POST.get('observation', '')
            
            if not product_id:
                return JsonResponse({'success': False, 'error': 'Produto não especificado'})
            
            product = Product.objects.get(id=product_id, is_active=True)
            
            order_item = OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                observation=observation,
                subtotal=product.price * int(quantity)
            )
            
            order.calculate_total()
            
            return JsonResponse({
                'success': True,
                'item_id': order_item.id,
                'item_name': product.name,
                'quantity': quantity,
                'subtotal': float(order_item.subtotal),
                'order_total': float(order.total)
            })
            
        except Order.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Comanda não encontrada'})
        except Product.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Produto não encontrado'})
    
    return JsonResponse({'success': False, 'error': 'Método não permitido'})

@login_required
@check_user_type(['garcom'])
def remove_item_ajax(request, item_id):
    if request.method == 'POST':
        try:
            order_item = OrderItem.objects.get(id=item_id)
            order = order_item.order
            
            if order.status == 'aberta' and order.waiter == request.user:
                order_item.delete()
                order.calculate_total()
                
                return JsonResponse({
                    'success': True,
                    'order_total': float(order.total)
                })
            else:
                return JsonResponse({'success': False, 'error': 'Permissão negada'})
                
        except OrderItem.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Item não encontrado'})
    
    return JsonResponse({'success': False, 'error': 'Método não permitido'})

@login_required
@check_user_type(['caixa'])
def dashboard_data(request):
    today = timezone.now().date()
    
    open_orders_count = Order.objects.filter(status='aberta').count()
    
    closed_today = Order.objects.filter(
        status='fechada',
        closed_at__date=today
    )
    closed_count = closed_today.count()
    
    total_today = closed_today.aggregate(total=Sum('total'))['total'] or 0
    
    recent_closed = closed_today.order_by('-closed_at')[:5]
    recent_data = []
    for order in recent_closed:
        recent_data.append({
            'id': order.id,
            'table_number': order.table_number or order.customer_name or f"#{order.id}",
            'total': float(order.total),
            'closed_at': order.closed_at.strftime('%H:%M'),
            'payment_method': order.payment.get_method_display() if order.payment else 'N/A'
        })
    
    return JsonResponse({
        'open_orders_count': open_orders_count,
        'closed_today_count': closed_count,
        'total_today': float(total_today),
        'recent_closed': recent_data
    })