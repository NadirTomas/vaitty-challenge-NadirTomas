from rapihogar.models import Company
from rest_framework import routers
from django.urls import path, include
from .views import CompanyViewSet, SecretView, TecnicoViewSet, InformeViewSet, PedidoViewSet

router = routers.DefaultRouter()
router.register(r'company', CompanyViewSet, basename='company')
router.register(r'stats', SecretView, basename='stats')
router.register(r'tecnicos', TecnicoViewSet, basename='tecnicos')
router.register(r'informe', InformeViewSet, basename='informe')
router.register(r'pedidos', PedidoViewSet, basename='pedidos')


urlpatterns = [
    path('', include(router.urls)),
]
