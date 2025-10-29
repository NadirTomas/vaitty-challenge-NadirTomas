import json
from rapihogar.models import User, Tecnico, Pedido, Scheme
from django.urls import reverse

from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from rapihogar.models import Company


class CompanyListCreateAPIViewTestCase(APITestCase):
    url = reverse("company-list")

    def setUp(self):
        self.username = "user_test"
        self.email = "test@rapihigar.com"
        self.password = "Rapi123"
        self.user = User.objects.create_user(self.username, self.email, self.password)
        self.token = Token.objects.create(user=self.user)
        self.api_authentication()

    def api_authentication(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_create_company(self):
        response = self.client.post(self.url,
                                    {
                                        "name": "company delete!",
                                        "phone": "123456789",
                                        "email": "test@rapihigar.com",
                                        "website": "http://www.rapitest.com"
                                    }
                                    )
        self.assertEqual(201, response.status_code)

    def test_list_company(self):
        response = self.client.get(self.url)
        self.assertEqual(200, response.status_code)
        self.assertTrue(len(json.loads(response.content)) == Company.objects.count())


class TecnicoViewSetTestCase(APITestCase):
    
    def setUp(self):
        self.username = "user_test"
        self.email = "test@rapihogar.com"
        self.password = "Rapi123"
        self.user = User.objects.create_user(self.username, self.email, self.password)
        self.token = Token.objects.create(user=self.user)
        
        # Crear un técnico de prueba
        self.tecnico_user = User.objects.create_user(
            "tecnico_test",
            "tecnico@test.com",
            "password123",
            first_name="Test",
            last_name="Tecnico"
        )
        self.tecnico = Tecnico.objects.create(
            user=self.tecnico_user,
            speciality="Electricidad"
        )
        
        # Crear scheme
        self.scheme = Scheme.objects.create(name="Test Scheme")
        
        # Crear pedido de prueba
        self.pedido = Pedido.objects.create(
            client=self.user,
            tecnico=self.tecnico,
            hours_worked=20,
            scheme=self.scheme
        )
        
        self.api_authentication()
    
    def api_authentication(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
    
    def test_list_tecnicos(self):
        url = reverse('tecnicos-list')
        response = self.client.get(url)
        
        self.assertEqual(200, response.status_code)
        data = json.loads(response.content)
        self.assertIsInstance(data, list)
        self.assertTrue(len(data) > 0)
        
        # Verificar estructura de respuesta
        tecnico_data = data[0]
        self.assertIn('nombre_completo', tecnico_data)
        self.assertIn('horas_trabajadas', tecnico_data)
        self.assertIn('total_cobrar', tecnico_data)
        self.assertIn('cantidad_pedidos', tecnico_data)
    
    def test_filter_tecnicos_by_name(self):
        url = reverse('tecnicos-list')
        response = self.client.get(url, {'nombre': 'Test'})
        
        self.assertEqual(200, response.status_code)
        data = json.loads(response.content)
        self.assertIsInstance(data, list)
        # Verificar que el filtro funciona
        for item in data:
            self.assertIn('Test', item['nombre_completo'])
    
    def test_calculo_pago_20_horas(self):
        """Prueba el cálculo de pago con 20 horas (debería ser $4200 según el ejemplo)"""
        # Según tabla: 20 horas = 15-28 => $250/hora con 16% descuento
        # Total = (20 * 250) - (20 * 250 * 0.16) = 5000 - 800 = 4200
        url = reverse('tecnicos-list')
        response = self.client.get(url)
        
        data = json.loads(response.content)
        test_tecnico = next((t for t in data if t['horas_trabajadas'] == 20), None)
        
        if test_tecnico:
            self.assertEqual(test_tecnico['total_cobrar'], 4200.0)


class InformeViewSetTestCase(APITestCase):
    
    def setUp(self):
        self.username = "user_test"
        self.email = "test@rapihogar.com"
        self.password = "Rapi123"
        self.user = User.objects.create_user(self.username, self.email, self.password)
        self.token = Token.objects.create(user=self.user)
        
        # Crear técnicos de prueba
        self.tecnico1_user = User.objects.create_user(
            "tecnico1",
            "tecnico1@test.com",
            "password123",
            first_name="Tecnico",
            last_name="Uno"
        )
        self.tecnico1 = Tecnico.objects.create(user=self.tecnico1_user)
        
        self.tecnico2_user = User.objects.create_user(
            "tecnico2",
            "tecnico2@test.com",
            "password123",
            first_name="Tecnico",
            last_name="Dos"
        )
        self.tecnico2 = Tecnico.objects.create(user=self.tecnico2_user)
        
        self.scheme = Scheme.objects.create(name="Test Scheme")
        
        # Crear pedidos con diferentes horas
        Pedido.objects.create(
            client=self.user,
            tecnico=self.tecnico1,
            hours_worked=10,
            scheme=self.scheme
        )
        Pedido.objects.create(
            client=self.user,
            tecnico=self.tecnico2,
            hours_worked=25,
            scheme=self.scheme
        )
        
        self.api_authentication()
    
    def api_authentication(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
    
    def test_informe_endpoint(self):
        url = reverse('informe-list')
        response = self.client.get(url)
        
        self.assertEqual(200, response.status_code)
        data = json.loads(response.content)
        
        # Verificar estructura
        self.assertIn('monto_promedio', data)
        self.assertIn('tecnicos_bajo_promedio', data)
        self.assertIn('ultimo_trabajador_monto_minimo', data)
        self.assertIn('ultimo_trabajador_monto_maximo', data)


class PedidoViewSetTestCase(APITestCase):
    
    def setUp(self):
        self.username = "user_test"
        self.email = "test@rapihogar.com"
        self.password = "Rapi123"
        self.user = User.objects.create_user(self.username, self.email, self.password)
        self.token = Token.objects.create(user=self.user)
        
        self.tecnico_user = User.objects.create_user(
            "tecnico_test",
            "tecnico@test.com",
            "password123",
            first_name="Test",
            last_name="Tecnico"
        )
        self.tecnico = Tecnico.objects.create(user=self.tecnico_user)
        
        self.scheme = Scheme.objects.create(name="Test Scheme")
        
        self.pedido = Pedido.objects.create(
            client=self.user,
            tecnico=self.tecnico,
            hours_worked=10,
            scheme=self.scheme
        )
        
        self.api_authentication()
    
    def api_authentication(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
    
    def test_update_pedido(self):
        url = reverse('pedidos-detail', kwargs={'pk': self.pedido.id})
        
        # Actualizar horas trabajadas
        data = {'hours_worked': 15}
        response = self.client.patch(url, data)
        
        self.assertEqual(200, response.status_code)
        response_data = json.loads(response.content)
        self.assertEqual(response_data['hours_worked'], 15)
    
    def test_list_pedidos(self):
        url = reverse('pedidos-list')
        response = self.client.get(url)
        
        self.assertEqual(200, response.status_code)
        data = json.loads(response.content)
        self.assertIsInstance(data, list)
        self.assertTrue(len(data) > 0)
