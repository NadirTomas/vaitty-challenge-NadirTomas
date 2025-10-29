from rest_framework import viewsets, permissions, serializers
from rapihogar.models import Company, Pedido, Tecnico
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action
import logging
from django.conf import settings
from django.db.models import Sum

logger = logging.getLogger(__name__)


def calcular_pago(horas):
    """
    Calcula el pago según la tabla de horas trabajadas.
    
    """
    if horas <= 14:
        valor_hora = 200
        descuento = 0.15
    elif horas <= 28:
        valor_hora = 250
        descuento = 0.16
    elif horas <= 47:
        valor_hora = 300
        descuento = 0.17
    else:  # > 48
        valor_hora = 350
        descuento = 0.18
    
    total = (horas * valor_hora) * (1 - descuento)
    return total

class CompanySerializer(serializers.ModelSerializer):
  
    class Meta:
        model = Company
        fields = '__all__'


class PedidoSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Pedido
        fields = '__all__'


class PedidoViewSet(viewsets.ModelViewSet):
    """ViewSet para gestionar pedidos"""
    queryset = Pedido.objects.all()
    serializer_class = PedidoSerializer
    
    http_method_names = ['get', 'put', 'patch']  # Solo permitir GET, PUT, PATCH

class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class = CompanySerializer
    queryset = Company.objects.all()
    
    http_method_names = ['get']  # Solo permitir GET

    def list(self, request, *args, **kwargs):
        try:
            companies = self.get_queryset()
            data = []
            for company in companies:
                # Validar que email no sea None antes de llamar lower()
                email_lower = company.email.lower() if company.email else ''
                data.append({
                    "id": company.id,
                    "name": company.name,
                    "email": email_lower
                })

            return Response(data)
        except Exception as e:
            logger.error("Error procesando CompanyViewSet.list", exc_info=True)
            return Response({"error": "Ocurrió un error inesperado."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SecretView(viewsets.ModelViewSet):
    serializer_class = PedidoSerializer
    queryset = Pedido.objects.all()
    
    http_method_names = ['get']  # Solo permitir GET

    def list(self, request, *args, **kwargs):
        try:
            # Validar que el setting existe antes de usarlo
            secret_client_id = getattr(settings, 'SECRET_CLIENT_ID', None)
            if secret_client_id:
                pedidos = Pedido.objects.filter(client__pk=secret_client_id)
            else:
                pedidos = Pedido.objects.none()  # Retorna queryset vacío
            return Response(pedidos.values())
        except Exception as e:
            logger.error("Error procesando SecretView.list", exc_info=True)
            return Response({"error": "Ocurrió un error inesperado."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TecnicoViewSet(viewsets.ModelViewSet):
    """ViewSet para listar técnicos con sus estadísticas de trabajo"""
    
    http_method_names = ['get']  # Solo permitir GET
    
    def list(self, request, *args, **kwargs):
        try:
            # Obtener filtro por nombre si existe
            nombre_filtro = request.query_params.get('nombre', '').strip()
            
            # Obtener todos los técnicos
            tecnicos = Tecnico.objects.all()
            
            # Aplicar filtro por nombre si se proporciona
            if nombre_filtro:
                tecnicos = tecnicos.filter(
                    user__first_name__icontains=nombre_filtro
                ) | tecnicos.filter(
                    user__last_name__icontains=nombre_filtro
                ) | tecnicos.filter(
                    user__email__icontains=nombre_filtro
                )
            
            # Preparar la respuesta
            data = []
            for tecnico in tecnicos:
                # Calcular horas totales trabajadas
                pedidos_tecnico = Pedido.objects.filter(tecnico=tecnico)
                horas_trabajadas = pedidos_tecnico.aggregate(
                    total=Sum('hours_worked')
                )['total'] or 0
                
                # Calcular total a cobrar
                total_cobrar = calcular_pago(horas_trabajadas)
                
                # Contar cantidad de pedidos
                cantidad_pedidos = pedidos_tecnico.count()
                
                data.append({
                    'nombre_completo': tecnico.full_name,
                    'horas_trabajadas': horas_trabajadas,
                    'total_cobrar': round(total_cobrar, 2),
                    'cantidad_pedidos': cantidad_pedidos
                })
            
            return Response(data)
            
        except Exception as e:
            logger.error("Error procesando TecnicoViewSet.list", exc_info=True)
            return Response(
                {"error": "Ocurrió un error inesperado."}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class InformeViewSet(viewsets.ModelViewSet):
    """ViewSet para el informe de técnicos"""
    
    http_method_names = ['get']  # Solo permitir GET
    
    def list(self, request, *args, **kwargs):
        try:
            # Obtener todos los técnicos con sus datos
            tecnicos = Tecnico.objects.all().order_by('user__id')
            
            tecnicos_data = []
            for tecnico in tecnicos:
                pedidos_tecnico = Pedido.objects.filter(tecnico=tecnico)
                horas_trabajadas = pedidos_tecnico.aggregate(
                    total=Sum('hours_worked')
                )['total'] or 0
                
                total_cobrar = calcular_pago(horas_trabajadas)
                
                # Obtener el último pedido para determinar orden
                ultimo_pedido = pedidos_tecnico.order_by('-id').first()
                
                tecnicos_data.append({
                    'tecnico': tecnico,
                    'total_cobrar': total_cobrar,
                    'horas_trabajadas': horas_trabajadas,
                    'ultimo_pedido_id': ultimo_pedido.id if ultimo_pedido else 0
                })
            
            # Calcular promedio
            if tecnicos_data:
                promedio = sum(t['total_cobrar'] for t in tecnicos_data) / len(tecnicos_data)
            else:
                promedio = 0
            
            # Técnicos que cobraron menos que el promedio
            tecnicos_bajo_promedio = [
                {
                    'nombre_completo': t['tecnico'].full_name,
                    'horas_trabajadas': t['horas_trabajadas'],
                    'total_cobrar': round(t['total_cobrar'], 2)
                }
                for t in tecnicos_data
                if t['total_cobrar'] < promedio
            ]
            
            # Último trabajador ingresado que cobró el monto más bajo
            tecnico_minimo = min(
                (t for t in tecnicos_data if t['total_cobrar'] == min(tt['total_cobrar'] for tt in tecnicos_data)),
                key=lambda x: x['ultimo_pedido_id'],
                default=None
            )
            ultimo_minimo = {
                'nombre_completo': tecnico_minimo['tecnico'].full_name,
                'horas_trabajadas': tecnico_minimo['horas_trabajadas'],
                'total_cobrar': round(tecnico_minimo['total_cobrar'], 2)
            } if tecnico_minimo else None
            
            # Último trabajador ingresado que cobró el monto más alto
            tecnico_maximo = max(
                (t for t in tecnicos_data if t['total_cobrar'] == max(tt['total_cobrar'] for tt in tecnicos_data)),
                key=lambda x: x['ultimo_pedido_id'],
                default=None
            )
            ultimo_maximo = {
                'nombre_completo': tecnico_maximo['tecnico'].full_name,
                'horas_trabajadas': tecnico_maximo['horas_trabajadas'],
                'total_cobrar': round(tecnico_maximo['total_cobrar'], 2)
            } if tecnico_maximo else None
            
            response = {
                'monto_promedio': round(promedio, 2),
                'tecnicos_bajo_promedio': tecnicos_bajo_promedio,
                'ultimo_trabajador_monto_minimo': ultimo_minimo,
                'ultimo_trabajador_monto_maximo': ultimo_maximo
            }
            
            return Response(response)
            
        except Exception as e:
            logger.error("Error procesando InformeViewSet.list", exc_info=True)
            return Response(
                {"error": "Ocurrió un error inesperado."}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )