@echo off
echo ========================================
echo Rapihogar - Setup Script
echo ========================================
echo.
echo Este script solo afecta los contenedores de este proyecto.
echo Otros contenedores Docker no se modificaran.
echo.
echo [1/6] Deteniendo contenedores de Rapihogar...
docker-compose down
echo.

echo [2/6] Construyendo contenedores...
docker-compose build
echo.

echo [3/6] Iniciando contenedores...
docker-compose up -d
echo.

echo [4/6] Esperando a que la base de datos este lista...
timeout /t 10 /nobreak >nul
echo.

echo [5/6] Aplicando migraciones...
docker exec vaitty-challenge-web-1 python manage.py migrate
echo.

echo [6/6] Cargando datos iniciales...
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/user.json --app rapihogar.user
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/company.json --app rapihogar.company
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/scheme.json --app rapihogar.scheme
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/pedido.json --app rapihogar.pedido
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/tecnico.json --app rapihogar.user

echo.
echo [7/8] Creando superusuario...
docker exec vaitty-challenge-web-1 python manage.py shell -c "from rapihogar.models import User; user, created = User.objects.get_or_create(email='admin2@rapihogar.com', defaults={'username': 'admin2', 'is_staff': True, 'is_superuser': True}); user.set_password('admin123'); user.is_staff=True; user.is_superuser=True; user.save(); print('Superusuario creado' if created else 'Superusuario ya existe, password actualizado')"

echo.
echo ========================================
echo Setup completado exitosamente!
echo ========================================
echo.
echo Acceso al Admin: http://localhost/admin
echo Usuario: admin2@rapihogar.com
echo Password: admin123
echo.
echo Endpoints disponibles:
echo - http://localhost/api/tecnicos/
echo - http://localhost/api/informe/
echo - http://localhost/api/pedidos/
echo.
echo [8/8] Verificando que los endpoints funcionen...
timeout /t 3 /nobreak >nul
curl.exe -s -o nul -w "Status: %%{http_code}\n" http://localhost/api/tecnicos/
curl.exe -s -o nul -w "Status: %%{http_code}\n" http://localhost/api/informe/
curl.exe -s -o nul -w "Status: %%{http_code}\n" http://localhost/api/pedidos/
curl.exe -s -o nul -w "Status: %%{http_code}\n" http://localhost/api/company/
echo.
echo Para generar pedidos:
echo docker exec vaitty-challenge-web-1 python manage.py generar_pedidos 10
echo.
pause

