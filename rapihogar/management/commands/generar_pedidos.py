import random
from django.core.management.base import BaseCommand
from rapihogar.models import Tecnico, User, Scheme, Pedido


class Command(BaseCommand):
    help = 'Genera N pedidos con técnico, cliente y horas aleatorias'

    def add_arguments(self, parser):
        parser.add_argument(
            'cantidad',
            type=int,
            help='Número de pedidos a generar (entre 1 y 100)'
        )

    def handle(self, *args, **options):
        cantidad = options['cantidad']
        
        # Validar que N esté entre 1 y 100
        if cantidad < 1 or cantidad > 100:
            self.stdout.write(
                self.style.ERROR(
                    f'Error: La cantidad debe estar entre 1 y 100 (inclusive). '
                    f'Valor ingresado: {cantidad}'
                )
            )
            return
        
        # Obtener todos los técnicos, clientes y esquemas disponibles
        tecnicos = list(Tecnico.objects.all())
        if not tecnicos:
            self.stdout.write(
                self.style.ERROR('Error: No hay técnicos disponibles en la base de datos.')
            )
            return
        
        usuarios = list(User.objects.all())
        if not usuarios:
            self.stdout.write(
                self.style.ERROR('Error: No hay usuarios disponibles en la base de datos.')
            )
            return
        
        esquemas = list(Scheme.objects.all())
        if not esquemas:
            self.stdout.write(
                self.style.ERROR('Error: No hay esquemas disponibles en la base de datos.')
            )
            return
        
        # Generar los pedidos
        pedidos_creados = []
        for i in range(cantidad):
            tecnico = random.choice(tecnicos)
            cliente = random.choice(usuarios)
            horas = random.randint(1, 10)
            esquema = random.choice(esquemas)
            
            pedido = Pedido.objects.create(
                client=cliente,
                tecnico=tecnico,
                hours_worked=horas,
                scheme=esquema,
                type_request=Pedido.PEDIDO
            )
            pedidos_creados.append(pedido)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'✓ Se generaron exitosamente {cantidad} pedidos.'
            )
        )
        
        # Mostrar resumen
        for pedido in pedidos_creados[:5]:  # Mostrar solo los primeros 5
            self.stdout.write(
                f'  - Pedido {pedido.id}: {pedido.tecnico.full_name} '
                f'→ {pedido.client.full_name} ({pedido.hours_worked} horas)'
            )
        
        if len(pedidos_creados) > 5:
            self.stdout.write(f'  ... y {len(pedidos_creados) - 5} más.')

