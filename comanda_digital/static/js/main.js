// Auto-refresh para dashboard do caixa
if (window.location.pathname.includes('caixa')) {
    function refreshOpenOrders() {
        fetch('/api/open-orders-count/')
            .then(response => response.json())
            .then(data => {
                // Atualizar badge ou notificar se houver mudanças
                const currentCount = parseInt(document.querySelector('.stat-card h3')?.textContent || '0');
                if (data.count > currentCount) {
                    showNotification('Nova comanda aberta!');
                }
            })
            .catch(error => console.error('Erro ao buscar dados:', error));
    }
    
    // Atualizar a cada 30 segundos
    setInterval(refreshOpenOrders, 30000);
}

// Notificações
function showNotification(message) {
    if ('Notification' in window && Notification.permission === 'granted') {
        new Notification('Comanda Digital', {
            body: message,
            icon: '/static/images/icon.png'
        });
    } else if ('Notification' in window && Notification.permission !== 'denied') {
        Notification.requestPermission().then(permission => {
            if (permission === 'granted') {
                new Notification('Comanda Digital', {
                    body: message,
                    icon: '/static/images/icon.png'
                });
            }
        });
    }
    
    // Também mostrar notificação na tela
    const notification = document.createElement('div');
    notification.className = 'alert alert-success notification';
    notification.innerHTML = `
        <i class="fas fa-bell"></i>
        ${message}
    `;
    document.querySelector('.main-content .container').prepend(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

// Formatação de moeda
function formatCurrency(value) {
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
    }).format(value);
}

// Validação de formulários
document.addEventListener('DOMContentLoaded', function() {
    // Validar quantidade mínima
    const quantityInputs = document.querySelectorAll('input[type="number"][min]');
    quantityInputs.forEach(input => {
        input.addEventListener('change', function() {
            const min = parseInt(this.getAttribute('min'));
            if (this.value < min) {
                this.value = min;
            }
        });
    });
    
    // Atualizar preço ao selecionar produto
    const productSelect = document.getElementById('id_product');
    if (productSelect) {
        productSelect.addEventListener('change', function() {
            const selectedOption = this.options[this.selectedIndex];
            const price = selectedOption.getAttribute('data-price');
            if (price) {
                // Aqui você pode atualizar um campo de preview se necessário
                console.log('Preço selecionado:', price);
            }
        });
    }
});

// Confirmar exclusão
function confirmDelete(message = 'Tem certeza que deseja excluir?') {
    return confirm(message);
}

// Auto-refresh para dashboard do caixa
if (window.location.pathname.includes('caixa')) {
    function refreshOpenOrders() {
        fetch('/api/open-orders-count/')
            .then(response => response.json())
            .then(data => {
                // Atualizar badge ou notificar se houver mudanças
                const countElement = document.getElementById('open-orders-count');
                if (countElement) {
                    const currentCount = parseInt(countElement.textContent || '0');
                    if (data.count > currentCount) {
                        showNotification('Nova comanda aberta!');
                    }
                    countElement.textContent = data.count;
                }
            })
            .catch(error => console.error('Erro ao buscar dados:', error));
    }
    
    // Atualizar a cada 30 segundos
    setInterval(refreshOpenOrders, 30000);
}

// Notificações
function showNotification(message) {
    if ('Notification' in window && Notification.permission === 'granted') {
        new Notification('Comanda Digital', {
            body: message,
            icon: '/static/images/icon.png'
        });
    } else if ('Notification' in window && Notification.permission !== 'denied') {
        Notification.requestPermission().then(permission => {
            if (permission === 'granted') {
                new Notification('Comanda Digital', {
                    body: message,
                    icon: '/static/images/icon.png'
                });
            }
        });
    }
    
    // Também mostrar notificação na tela
    const notification = document.createElement('div');
    notification.className = 'alert alert-success notification';
    notification.innerHTML = `
        <i class="fas fa-bell"></i>
        ${message}
    `;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 1000;
        animation: slideInRight 0.3s ease-out, fadeOut 0.3s 2.7s ease-out forwards;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Adicionar estilos CSS para notificações
const notificationStyles = document.createElement('style');
notificationStyles.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes fadeOut {
        from {
            opacity: 1;
        }
        to {
            opacity: 0;
        }
    }
    
    .notification {
        max-width: 300px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
`;
document.head.appendChild(notificationStyles);

// Formatação de moeda
function formatCurrency(value) {
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
    }).format(value);
}

// Validação de formulários
document.addEventListener('DOMContentLoaded', function() {
    // Validar quantidade mínima
    const quantityInputs = document.querySelectorAll('input[type="number"][min]');
    quantityInputs.forEach(input => {
        input.addEventListener('change', function() {
            const min = parseInt(this.getAttribute('min'));
            if (this.value < min) {
                this.value = min;
            }
        });
    });
    
    // Atualizar preço ao selecionar produto
    const productSelect = document.getElementById('id_product');
    if (productSelect) {
        productSelect.addEventListener('change', function() {
            const selectedOption = this.options[this.selectedIndex];
            const price = selectedOption.getAttribute('data-price');
            if (price) {
                // Aqui você pode atualizar um campo de preview se necessário
                console.log('Preço selecionado:', price);
            }
        });
    }
    
    // Confirmar exclusão
    const deleteButtons = document.querySelectorAll('a[href*="delete"], a[href*="remover"]');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('Tem certeza que deseja excluir?')) {
                e.preventDefault();
            }
        });
    });
    
    // Logout confirm
    const logoutButton = document.querySelector('.btn-logout');
    if (logoutButton) {
        logoutButton.addEventListener('click', function(e) {
            if (!confirm('Deseja realmente sair do sistema?')) {
                e.preventDefault();
            }
        });
    }
});

// Funções para dashboard
function updateClock() {
    const now = new Date();
    const clockElement = document.getElementById('clock');
    if (clockElement) {
        clockElement.textContent = now.toLocaleTimeString('pt-BR');
    }
}

// Atualizar relógio a cada segundo
setInterval(updateClock, 1000);

// Inicializar relógio
updateClock();