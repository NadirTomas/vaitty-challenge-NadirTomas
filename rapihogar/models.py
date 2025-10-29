from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, UserManager


class User(AbstractBaseUser, PermissionsMixin):    
    email = models.EmailField(_('email address'), unique=True)
    username = models.CharField(max_length=765, blank=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    whatsapp_phone = models.CharField(
        max_length=1024,
        blank=True,
        null=True,
        db_index=True,
        verbose_name="Telefono WhatsApp (+54)"
    )
    last_name = models.CharField(
        max_length=100,
        null=True,
    )
    first_name = models.CharField(
        max_length=100,
        null=True,
    )
    
    @property
    def full_name(self):
        return u"{} {}".format(self.first_name if self.first_name else '',
                               self.last_name if self.last_name else '')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'username']

    objects = UserManager()

    class Meta:
        app_label = 'rapihogar'
        verbose_name = _('RapiHogar User')
        verbose_name_plural = _('RapiHogar Users')  


class Scheme(models.Model):
    name = models.CharField(max_length=50)

    class Meta:
        app_label = 'rapihogar'
        verbose_name = _('Esquema de un pedido')
        verbose_name_plural = _('Esquemas de pedidos')


class Company(models.Model):
    name = models.CharField(max_length=50)
    phone = models.CharField(max_length=15)
    email = models.CharField(max_length=80, blank=True, null=True)
    website = models.CharField(max_length=100)

    class Meta:
        app_label = 'rapihogar'
        verbose_name = _('Empresa')
        verbose_name_plural = _('Empresas')


class Tecnico(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='tecnico', verbose_name='usuario')
    speciality = models.CharField(max_length=100, blank=True, null=True, verbose_name='especialidad')
    
    @property
    def full_name(self):
        return self.user.full_name
    
    class Meta:
        app_label = 'rapihogar'
        verbose_name = _('Técnico')
        verbose_name_plural = _('Técnicos')
    
    def __str__(self):
        return f"{self.user.full_name}"

class Pedido(models.Model):
    SOLICITUD = 0
    PEDIDO = 1

    TIPO_PEDIDO = (
        (SOLICITUD, 'Solicitud'),
        (PEDIDO, 'Pedido'),
    )
    type_request = models.IntegerField(
        choices=TIPO_PEDIDO,
        db_index=True,
        default=PEDIDO
    )
    client = models.ForeignKey(
        User,
        verbose_name='cliente',
        on_delete=models.CASCADE,
        related_name='pedidos_cliente'
    )
    tecnico = models.ForeignKey(
        'Tecnico',
        verbose_name='técnico',
        on_delete=models.CASCADE,
        related_name='pedidos',
        null=True,
        blank=True
    )
    scheme = models.ForeignKey(
        Scheme,
        null=True,
        on_delete=models.CASCADE
    )
    hours_worked = models.IntegerField(default=0)

    class Meta:
        app_label = 'rapihogar'
        verbose_name_plural = 'pedidos'
        ordering = ('-id', )
