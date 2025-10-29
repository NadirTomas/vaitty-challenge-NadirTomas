# Instrucciones de Configuración - Rapihogar

## Inicio Rápido

### Windows
```bash
setup.bat
```

### Linux/Mac
```bash
chmod +x setup.sh
./setup.sh
```

El script:
1. Construye las imágenes Docker
2. Inicia los contenedores (PostgreSQL, Django, Nginx)
3. Aplica migraciones
4. Carga datos iniciales (usuarios, técnicos, etc.)
5. Crea superusuario

### Pasos Manuales

```bash
# 1. Construir e iniciar
docker-compose build
docker-compose up -d

# 2. Aplicar migraciones
docker exec vaitty-challenge-web-1 python manage.py migrate

# 3. Cargar datos iniciales
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/user.json --app rapihogar.user
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/company.json --app rapihogar.company
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/scheme.json --app rapihogar.scheme
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/pedido.json --app rapihogar.pedido
docker exec vaitty-challenge-web-1 python manage.py loaddata rapihogar/fixtures/tecnico.json --app rapihogar.user

# 4. Crear superusuario
docker exec vaitty-challenge-web-1 python manage.py shell -c "from rapihogar.models import User; User.objects.create_user('admin2', 'admin2@rapihogar.com', 'admin123', is_staff=True, is_superuser=True)"
```

## Proyecto

- **URL**: http://localhost
- **Admin**: http://localhost/admin
  - Usuario: admin2@rapihogar.com
  - Password: admin123

## Generar Pedidos de Prueba

```bash
docker exec vaitty-challenge-web-1 python manage.py generar_pedidos 10
```

## Base de Datos PostgreSQL

**Credenciales:**
- Host: localhost
- Puerto: 5432
- Database: rapihogar_db
- Usuario: rapihogar
- Password: rapihogar123

**Conectarse:**
```bash
docker exec -it vaitty-challenge-db-1 psql -U rapihogar -d rapihogar_db
```

## Comandos Útiles

```bash
# Ver logs
docker-compose logs -f web

# Ver estado de contenedores
docker-compose ps

# Reiniciar servicios
docker-compose restart

# Detener todo
docker-compose down

# Ejecutar tests
docker exec vaitty-challenge-web-1 python manage.py test api.tests
```
