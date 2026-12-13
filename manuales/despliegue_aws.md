## 12. Despliegue en AWS EC2

La aplicación se desplegó el 9 de diciembre de 2026 en una instancia Amazon EC2, desde la rama `develop`, con Docker y Docker Compose.

**Dirección:** http://3.139.235.181 (cambia si la instancia se detiene y se vuelve a iniciar, ya que no usa IP elástica).

### 12.1 Arquitectura de despliegue

```text
Navegador
   | HTTP (80)
   v
Security Group
   v
EC2 Ubuntu 26.04 LTS (t3.small, us-east-2)
   Docker Engine + Docker Compose
     contenedor logic_detective (Flask + PySwip + SWI-Prolog), puerto 5000
       |
       v
     ~/datos/logic_detective.sqlite3 (archivo en el disco EBS de la instancia)
```

### 12.2 Instancia

| Elemento | Valor |
|---|---|
| Nombre | logic-detective-server |
| AMI | Ubuntu Server 26.04 LTS (x86_64) |
| Tipo | t3.small (2 vCPU, 2 GiB) |
| Región | us-east-2 |
| Almacenamiento | EBS gp3 |
| Acceso | SSH con par de claves |

Reglas de entrada del Security Group:

| Tipo | Puerto | Origen |
|---|---:|---|
| SSH | 22 | Solo la IP del administrador (/32) |
| HTTP | 80 | 0.0.0.0/0 |

### 12.3 Conexión (Windows, PowerShell)

```powershell
icacls .\llave.pem /inheritance:r
icacls .\llave.pem /grant:r "$($env:USERNAME):(R)"
ssh -i .\llave.pem ubuntu@IP_PUBLICA
```

### 12.4 Instalación y obtención del código

```bash
curl -fsSL https://get.docker.com | sudo sh
git clone -b develop https://github.com/Halex07/-IA1-Proyecto1_GRUPO12_VACDIC2026.git ~/ia1
mkdir -p ~/datos && touch ~/datos/logic_detective.sqlite3
```

### 12.5 Configuración de Compose para producción

Archivo `~/compose.aws.yml`. A diferencia del `docker-compose.yml` de desarrollo, no activa el modo de depuración, no monta el código fuente y guarda la base de datos fuera del contenedor.

```yaml
services:
  web:
    build: /home/ubuntu/ia1
    container_name: logic_detective
    ports:
      - "80:5000"
    volumes:
      - /home/ubuntu/datos/logic_detective.sqlite3:/app/logic_detective_python_integracion/logic_detective_python/logic_detective.sqlite3
    restart: unless-stopped
```

### 12.6 Despliegue y actualización

```bash
sudo docker compose -f ~/compose.aws.yml up -d --build
curl http://localhost/api/health
```

Para publicar cambios nuevos:

```bash
cd ~/ia1 && git pull && sudo docker compose -f ~/compose.aws.yml up -d --build
```

### 12.7 Validación realizada

| Prueba | Resultado |
|---|---|
| Construcción de la imagen y arranque del contenedor | Correcto |
| `GET /api/health` desde el servidor | `{"estado":"ok","motor":"SWI-Prolog/PySwip"}` |
| Acceso desde un navegador externo | La aplicación cargó |
| Persistencia al recrear el contenedor | El caso de prueba se conservó |

### 12.8 Limitaciones actuales

- Se sirve por HTTP, sin dominio ni certificado TLS.
- Usa el servidor de desarrollo de Flask (`flask run`), sin Gunicorn ni Nginx.
- La aplicación no tiene autenticación.
- No hay respaldos automáticos de la base de datos.

### 12.9 Evidencias

_Insertar capturas: aplicación en el navegador, instancia en ejecución, reglas del Security Group y salida de `sudo docker ps`._
