from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance, user_type='garcom')

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Cria ou atualiza o perfil do usuário.
    Usa update_or_create para evitar duplicidade.
    """
    if created:
        # Usa update_or_create para garantir que não cria duplicado
        Profile.objects.update_or_create(
            user=instance,
            defaults={'user_type': 'garcom'}
        )
    else:
        # Para atualizações, apenas salva se o perfil já existir
        try:
            instance.profile.save()
        except Profile.DoesNotExist:
            Profile.objects.create(user=instance, user_type='garcom')