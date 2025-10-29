""" Register models """
from django.contrib import admin
from .models import User, Company, Scheme, Pedido, Tecnico


@admin.register(Tecnico)
class TecnicoAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'speciality', 'user__email')
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 'speciality')
    list_filter = ('speciality',)
    
    def user__email(self, obj):
        return obj.user.email
    user__email.short_description = 'Email'


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'first_name', 'last_name', 'full_name', 'is_staff', 'is_active')
    search_fields = ('email', 'first_name', 'last_name', 'username')
    list_filter = ('is_staff', 'is_active')


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'website')
    search_fields = ('name', 'email', 'phone')


@admin.register(Scheme)
class SchemeAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'tecnico', 'type_request', 'hours_worked', 'scheme')
    search_fields = ('client__email', 'tecnico__user__first_name', 'tecnico__user__last_name')
    list_filter = ('type_request', 'scheme')
