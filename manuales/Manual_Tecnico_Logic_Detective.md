# Manual Técnico  
# Logic Detective: Diagnóstico y Farmacia

---

## Arquitectura · Python/Flask · Prolog · Docker · AWS EC2

### Universidad de San Carlos de Guatemala Facultad de Ingeniería Ingeniería
### en Ciencias y Sistemas Laboratorio de Inteligencia Artificial 1 ·
### Escuela de Vacaciones · Diciembre 2026

## Control del documento

| Campo | Descripción |
|---|---|
| Documento | Manual técnico |
| Versión | 1.0 documento base sujeto a actualización |
| Tecnologías | Python, Flask, PySwip, SWI-Prolog, SQLite, Docker, Docker Compose y AWS EC2 |
| Audiencia | Desarrollo, infraestructura, QA y evaluación técnica |

Estado de implementación: el motor SWI-Prolog fue reportado como
probado. La integración Python/PySwip está en construcción. Docker,
Compose y AWS se documentan como procedimientos previstos; no se afirma
que ya estén desplegados o validados.

## Índice

-   1.  Introducción
-   2.  Alcance y requisitos
-   3.  Arquitectura
-   4.  Componentes
-   5.  Estructura del repositorio
-   6.  Flujo de ejecución
-   7.  Instalación local
-   8.  Integración Python--Prolog
-   9.  API
-   10. Bitácora y persistencia
-   11. Docker y Compose
-   12. Despliegue en AWS EC2
-   13. Seguridad
-   14. Pruebas
-   15. Mantenimiento
-   16. Lista de entrega
-   17. Glosario y referencias

## 1. Introducción

Logic Detective: Diagnóstico y Farmacia es un sistema experto académico
que representa casos clínicos mediante una base de conocimiento en
Prolog. A partir de síntomas, signos, antecedentes, declaraciones y
resultados de pruebas, el motor lógico determina enfermedades
compatibles, identifica contradicciones, descarta diagnósticos y genera
conclusiones explicadas.

Este manual describe cómo integrar el motor Prolog con una aplicación
web Python, empaquetarla con Docker y Docker Compose y desplegarla en
una máquina virtual Amazon EC2.

El sistema tiene fines exclusivamente académicos. No sustituye la
evaluación ni el criterio de un profesional de la salud y no debe
utilizarse para atender pacientes reales.

### 1.1 Propósito

Establecer una guía reproducible para instalar, configurar, ejecutar,
probar, contenerizar, desplegar y mantener el sistema.

## 2. Alcance y requisitos

La solución se compone de un módulo de consulta, un módulo
administrativo y un motor de inferencia. Python gestiona la interfaz,
API e integración; Prolog ejecuta toda la lógica de inferencia.

### 2.1 Módulo de consulta

-   Seleccionar casos y consultar datos del paciente y motivo de
    consulta.

-   Explorar enfermedades candidatas, evidencias, antecedentes y
    factores de riesgo.

-   Interrogar al paciente o familiares y consultar declaraciones.

-   Solicitar pruebas y revisar resultados.

-   Consultar criterios de inclusión/exclusión, evolución temporal y
    contradicciones.

-   Solicitar pistas y revisar niveles de probabilidad.

-   Obtener diagnóstico, explicación, tratamiento recomendado y
    medicamentos descartados.

-   Registrar cada acción en la bitácora.

### 2.2 Módulo administrativo

-   Crear y editar casos clínicos y pacientes.

-   Gestionar enfermedades, síntomas, evidencias, pruebas, antecedentes
    y declaraciones.

-   Administrar medicamentos, principios activos, indicaciones,
    contraindicaciones, interacciones y dosis de referencia.

-   Visualizar la base de conocimiento y reflejar cambios
    administrativos en los hechos utilizados por Prolog.

### 2.3 Requisitos mínimos del motor

| Elemento | Mínimo del enunciado |
|---|---:|
| Casos clínicos | 3 |
| Enfermedades candidatas por caso | 4 |
| Evidencias por caso | 10 |
| Antecedentes/factores de riesgo por caso | 5 |
| Declaraciones por caso | 5 |
| Reglas por caso | 10 |
| Catálogo de medicamentos | 15 |
---
La base debe demostrar hechos, reglas, consultas, variables, predicados,
listas, recursividad, unificación, negación y cortes. Debe justificar
las conclusiones e incluir medicamentos recomendados o indicar
referencia médica cuando corresponda.

## 3. Arquitectura general

``` bash
Navegador
   | HTTP/HTTPS
   v
Nginx / proxy inverso (recomendado en AWS)
   |
   v
Flask: aplicación Python
   | PySwip                 | SQL
   v                        v
SWI-Prolog                SQLite
   |
Base de conocimiento: logic_detective.pl

AWS EC2 Ubuntu
  Docker Engine + Docker Compose
    contenedor de aplicación (Flask + PySwip + SWI-Prolog)
    volumen persistente para SQLite y datos
```

Flask recibe solicitudes HTTP. PySwip conecta el proceso Python con
SWI-Prolog. Prolog ejecuta las inferencias. SQLite conserva la bitácora.
En la primera versión, Flask y SWI-Prolog deben coexistir en el mismo
contenedor porque PySwip carga la biblioteca de SWI-Prolog en el entorno
de ejecución Python.

### 3.1 Decisiones

| Decisión | Razón |
| --- | --- |
| Prolog mantiene las inferencias | Evita duplicar reglas clínicas en  Python. |
| Flask expone API e interfaz | Centraliza validación, flujo y  respuestas HTTP. |
| PySwip integra ambos lenguajes | Permite invocar consultas Prolog  desde Python. |
| Docker empaqueta dependencias | Facilita reproducibilidad. |
| Compose coordina servicios | Declara aplicación, red y volúmenes.|
| EC2 aloja la aplicación | Proporciona una VM en la nube. |

## 4. Componentes y responsabilidades

| Componente | Responsabilidad | Tecnología |
| --- | --- | --- |
| Interfaz | Formularios y visualización | HTML/CSS/JavaScript |
| API | Rutas, validación y respuestas JSON | Python/Flask |
| Adaptador lógico | Carga y consultas Prolog | PySwip |
| Motor | Hechos, reglas e inferencias | SWI-Prolog |
| Bitácora | Registro de actividad | SQLite |
| Contenedores | Empaquetado y ejecución | Docker |
| Orquestación | Servicios y volúmenes | Compose |
| Infraestructura | Máquina virtual y almacenamiento | AWS EC2/EBS |

## 5. Estructura del repositorio

logic_detective/ ├── app.py ├── prolog_service.py ├── config.py ├──
database.py ├── logic_detective.pl ├── requirements.txt ├── Dockerfile
├── compose.yaml ├── .dockerignore ├── .env.example ├── README.md ├──
instance/ └── templates/ └── index.html

| Archivo | Función |
| --- | --- |
| app.py | Punto de entrada Flask y rutas. |
| prolog_service.py | Carga SWI-Prolog y encapsula consultas. |
| config.py | Rutas y configuración. |
| database.py | Inicializa SQLite y registra eventos. |
| logic_detective.pl | Hechos, reglas y predicados. |
| requirements.txt | Dependencias Python. |
| templates/index.html | Interfaz web. |
| Dockerfile | Construye imagen con Python y SWI-Prolog. |
| compose.yaml | Define servicios y persistencia. |
| .env.example | Plantilla de variables, sin secretos. |
| .dockerignore | Excluye archivos innecesarios. |

La estructura inicial de integración preparada incluía app.py,
prolog_service.py, config.py, database.py, logic_detective.pl,
requirements.txt, README.md y templates/index.html. Dockerfile y Compose
deben añadirse y ajustarse al repositorio definitivo.

## 6. Flujo de ejecución

1.  El usuario abre la web y selecciona un caso.

2.  Flask recibe la solicitud y valida identificador y parámetros.

3.  prolog_service invoca el motor mediante PySwip.

4.  SWI-Prolog evalúa hechos y reglas y devuelve soluciones.

5.  Python normaliza los resultados a estructuras serializables.

6.  Flask registra la acción y responde al navegador.

7.  La interfaz presenta evidencias, diagnóstico, explicación y datos
    farmacológicos.

### 6.1 Ciclo del agente

| Etapa | Aplicación |
| --- | --- |
| Percepción | Recibe síntomas, antecedentes, evidencias, declaraciones  y pruebas. |
| Razonamiento | PySwip invoca predicados y Prolog aplica reglas. |
| Acción | Flask presenta diagnósticos, contradicciones y  recomendaciones. |
| Aprendizaje/actualización | La bitácora conserva actividad y el
  administrador puede actualizar conocimiento; registrar no equivale a
  aprendizaje automático. |

## 7. Instalación local

### 7.1 Dependencias

``` bash
sudo apt update
sudo apt install -y swi-prolog python3 python3-venv python3-pip git
```

``` bash
swipl --version
```

### 7.2 Entorno virtual

``` bash
cd ~/ruta/al/repositorio/logic_detective
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

### 7.3 Dependencias Python

``` bash
pip install -r requirements.txt
```

El paquete inicial utilizó Flask 3.1.1 y PySwip 0.3.3. Deben verificarse
las versiones compatibles con Python y SWI-Prolog.

### 7.4 Ejecutar en desarrollo

``` bash
python app.py
```

Abrir http://127.0.0.1:5000. El servidor de desarrollo de Flask es
únicamente para pruebas; en AWS se recomienda Gunicorn detrás de Nginx.

## 8. Integración Python--Prolog

### 8.1 Carga del archivo

from pathlib import Path from pyswip import Prolog

BASE_DIR = Path(**file**).resolve().parent PROLOG_FILE = BASE_DIR /
"logic_detective.pl"

prolog = Prolog() prolog.consult(str(PROLOG_FILE))

Este fragmento ilustra la inicialización y debe adaptarse al servicio
existente. Resolver la ruta desde **file** evita depender del directorio
actual de ejecución.

### 8.2 Servicio de consultas

El adaptador debe ofrecer funciones de alto nivel, por ejemplo
obtener_casos(), obtener_investigacion(caso), obtener_diagnostico(caso)
y obtener_medicamentos(caso). Cada función debe invocar predicados
reales del motor y convertir átomos, listas y variables a datos que
Flask pueda serializar.

### 8.3 Validación

-   Validar que el caso exista y pertenezca a una lista permitida.

-   Validar tipos, longitudes y campos obligatorios.

-   No concatenar texto libre del usuario dentro de consultas Prolog.

-   Preferir variables de consulta y validaciones por lista permitida.

-   Controlar excepciones y no exponer trazas internas.

-   No permitir que una solicitud cargue archivos Prolog arbitrarios.

### 8.4 Prueba de integración

La prueba debe confirmar que SWI-Prolog carga, que el archivo de
conocimiento puede consultarse, que un caso de demostración devuelve el
resultado esperado y que los resultados se serializan correctamente a
JSON.

Los nombres y aridades de predicados deben comprobarse directamente en
logic_detective.pl. No asumir que una consulta funciona hasta
ejecutarla.

## 9. API

El paquete inicial de integración definió las rutas siguientes; deben
tratarse como contrato propuesto hasta completar las pruebas.

| Método | Ruta | Propósito |
| --- | --- | --- |
| GET | /api/health | Estado de API y dependencias. |
| GET | /api/casos | Casos disponibles. |
| GET | /api/casos/{caso}/investigacion | Información para investigar.  |
| GET | /api/casos/{caso}/diagnostico | Resultados de inferencia. |
| GET | /api/casos/{caso}/medicamentos | Recomendados y descartados.  |
| GET | /api/medicamentos | Catálogo farmacéutico. |
| GET | /api/casos/{caso}/bitacora | Historial de acciones. |
| Código HTTP | Significado |

| --- | --- |
| 200 | Solicitud correcta. |
| 400 | Parámetros inválidos. |
| 404 | Recurso inexistente. |
| 500 | Error interno. |
| 503 | Motor Prolog no disponible. |

## 10. Bitácora y persistencia

SQLite registra fecha y hora, acción, caso, usuario o sesión si existe,
y resultado general. No debe guardar contraseñas ni datos personales
innecesarios.

| Campo | Descripción |
| --- | --- |
| id | Identificador del evento. |
| fecha_hora | Marca temporal, preferiblemente UTC. |
| usuario | Identificador de usuario/sesión. |
| caso_id | Caso asociado. |
| accion | Consulta, prueba, pista o diagnóstico. |
| detalle | Resumen no sensible. |
| estado | Éxito o error. |

En Docker, la base de datos debe guardarse en un volumen persistente. Si
se guarda únicamente dentro de la capa efímera del contenedor, puede
perderse al recrearlo.

## 11. Docker y Docker Compose

### 11.1 Dockerfile de referencia

``` bash
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends 
    swi-prolog-nox gcc && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p /app/instance
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

Plantilla sujeta a validación: confirmar compatibilidad de Python,
PySwip y SWI-Prolog; instalar Gunicorn en requirements.txt; verificar
que el objeto Flask se llame app.

### 11.2 requirements.txt

Flask==3.1.1 pyswip==0.3.3 gunicorn

### 11.3 compose.yaml de referencia

``` bash
services:
  logic-detective:
    build: .
    restart: unless-stopped
    env_file: .env
    expose:
      - "5000"
    volumes:
      - logic_data:/app/instance
    healthcheck:
      test: ["CMD", "python", "-c",
        "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/health')"]
      interval: 30s
      timeout: 5s
      retries: 3

volumes:
  logic_data:
```

El ejemplo mantiene Flask dentro de la red Docker. Para pruebas directas
se puede mapear 5000:5000; en AWS se recomienda exponer 80/443 desde
Nginx y mantener Flask interno.

### 11.4 .dockerignore

``` bash
.git
.venv
__pycache__
*.pyc
.env
instance/*.sqlite3
*.log
```

### 11.5 Construcción y operación

``` bash
docker compose build
docker compose up -d
docker compose ps
docker compose logs -f logic-detective
```

``` bash
docker compose down
docker compose build --no-cache
docker compose up -d
```

No utilizar docker compose down -v en un entorno con datos que deban
conservarse: puede eliminar volúmenes.

## 12. Despliegue en AWS EC2

Se propone una instancia Amazon EC2 con Ubuntu Server LTS. Docker
ejecutará la aplicación en contenedores. El tamaño de instancia se
seleccionará según memoria, concurrencia y presupuesto; comenzar con un
tamaño pequeño para una demostración y dimensionar según mediciones.

### 12.1 Arquitectura de despliegue

Internet | Security Group: 80/443; SSH solo IP administrativa | EC2
Ubuntu | Docker Engine + Compose | Nginx (HTTPS / proxy inverso) |
Flask + PySwip + SWI-Prolog | Volumen Docker / almacenamiento EBS para
SQLite

### 12.2 Crear instancia EC2

1.  Abrir EC2 en la consola AWS y seleccionar Launch instance.

2.  Asignar nombre, por ejemplo logic-detective-server.

3.  Elegir Ubuntu Server LTS como AMI.

4.  Seleccionar tipo de instancia según presupuesto y carga esperada.

5.  Crear o seleccionar un par de claves SSH y guardar el archivo
    privado de forma segura.

6.  Configurar Security Group: SSH (22) solo desde IP administrativa;
    HTTP (80) y HTTPS (443) según acceso requerido.

7.  Asignar volumen EBS suficiente para sistema, imágenes, logs y datos.

8.  Revisar región, costos y configuración antes de lanzar.

Nunca abrir SSH 22 a 0.0.0.0/0. No exponer el puerto de desarrollo Flask
directamente a Internet.

### 12.3 Conexión SSH

``` bash
chmod 400 logic-detective-key.pem
ssh -i logic-detective-key.pem ubuntu@IP_PUBLICA_EC2
```

El usuario SSH depende de la AMI. En Ubuntu suele ser ubuntu. No copiar
la clave privada al repositorio ni a la instancia.

### 12.4 Instalar Docker

Instalar Docker Engine y el complemento Docker Compose siguiendo la
documentación oficial para la versión de Ubuntu de la instancia. Después
verificar:

``` bash
docker --version
docker compose version
sudo docker run hello-world
```

Agregar ubuntu al grupo docker concede privilegios equivalentes a root;
hacerlo únicamente si se acepta ese riesgo y se restringe el acceso SSH.

### 12.5 Obtener el repositorio

``` bash
git clone URL_REAL_DEL_REPOSITORIO
cd NOMBRE_DEL_REPOSITORIO
```

Utilizar la rama de despliegue acordada. Para repositorios privados,
configurar acceso seguro sin incluir tokens en URLs ni archivos
versionados.

### 12.6 Variables de entorno

cp .env.example .env nano .env chmod 600 .env

Excluir .env de Git y Docker. No almacenar credenciales AWS en el
código; usar roles IAM con permisos mínimos cuando la aplicación
necesite acceder a servicios AWS.

### 12.7 Desplegar

``` bash
docker compose build
docker compose up -d
docker compose ps
docker compose logs --tail=100
```

Validar health check, carga Prolog, consulta de diagnóstico,
persistencia de bitácora y recuperación después de reiniciar
contenedores. Solo entonces documentar el despliegue como exitoso.

### 12.8 Dominio y HTTPS

Para un servicio público estable, asociar un dominio a una dirección
pública estable (por ejemplo Elastic IP), configurar DNS, Nginx como
proxy inverso y un certificado TLS válido. Redirigir HTTP a HTTPS y
verificar renovación del certificado.

### 12.9 Respaldos

-   Guardar SQLite y datos en volumen persistente respaldado por EBS.

-   Realizar copias periódicas y probar restauración.

-   Tomar snapshots EBS antes de cambios importantes según retención.

-   Mantener la base de conocimiento y configuración versionadas en Git,
    sin secretos.

## 13. Seguridad y operación

-   Usar HTTPS para tráfico externo.

-   Restringir SSH por IP o configurar AWS Systems Manager.

-   Proteger el módulo administrativo con autenticación y autorización
    por roles.

-   Validar entradas y limitar tamaños de solicitudes.

-   No exponer trazas ni secretos en respuestas HTTP.

-   Ejecutar contenedores con usuario no privilegiado cuando sea viable.

-   Mantener actualizados sistema, dependencias e imágenes.

-   Aplicar mínimo privilegio IAM y no guardar claves AWS en el
    repositorio.

-   Separar datos persistentes de la imagen y restringir su acceso.

Usar casos ficticios o anonimizados. No incorporar nombres,
identificaciones, expedientes ni información de pacientes reales.
Registrar solo datos necesarios para fines académicos.

## 14. Pruebas y validación

| Nivel | Prueba | Aceptación |
| --- | --- | --- |
| Prolog | Suite de pruebas del conocimiento | Pruebas esperadas  pasan. |
| Python | Inicialización de Flask | Aplicación inicia. |
| Integración | Consulta de caso con PySwip | Predicados reales  devuelven resultados. |
| API | Health y rutas de casos | HTTP y JSON correctos. |
| Funcional | Resolver los casos de demostración | Evidencias,  contradicciones y diagnóstico. |
| Farmacia | Evaluar medicamentos | Recomendados y descartados  justificados. |
| Bitácora | Registrar acciones y consultar historial | Eventos  persistentes. |
| Docker | Build y Compose up | Contenedor activo y healthy. |
| Persistencia | Recrear contenedor | Datos conservados. |
| AWS | Acceso desde cliente externo | HTTPS accesible y puertos  controlados. |

### 14.1 Pruebas de humo

``` bash
curl -i http://127.0.0.1:5000/api/health
curl -i http://127.0.0.1:5000/api/casos
curl -i http://127.0.0.1:5000/api/casos/caso_fiebre/investigacion
curl -i http://127.0.0.1:5000/api/casos/caso_fiebre/diagnostico
curl -i http://127.0.0.1:5000/api/casos/caso_fiebre/medicamentos
```

Ejecutar solo cuando las rutas estén implementadas con esos nombres y el
identificador caso_fiebre exista en el motor.

## 15. Mantenimiento y solución de problemas

| Problema | Causa posible | Acción |
| --- | --- | --- |
| swipl no encontrado | No instalado o PATH incorrecto | Ejecutar  swipl --version. |
| PySwip no carga | Biblioteca nativa o incompatibilidad | Revisar  logs y versiones. |
| No encuentra .pl | Ruta relativa incorrecta | Resolver desde  **file** y revisar Dockerfile. |
| Predicado desconocido | Nombre/aridad incorrectos | Inspeccionar  archivo Prolog. |
| Resultado vacío | Caso no existe o reglas no unifican | Probar  consulta en SWI-Prolog. |
| Contenedor reinicia | Excepción o health check falla | Consultar  docker compose logs. |
| Bitácora desaparece | SQLite fuera del volumen | Revisar montaje y  ruta. |
| No hay acceso externo | Security Group, proxy o DNS | Revisar  80/443, Nginx y DNS. |
| Error 502 | Proxy no llega a Flask | Revisar red y puerto interno.  |
### 15.1 Comandos de operación

``` bash
docker compose ps
docker compose logs -f
docker compose restart logic-detective
docker compose down
docker compose up -d
docker image ls
docker system df
```

Antes de limpiar imágenes o volúmenes, verificar qué información se
eliminará. No borrar volúmenes persistentes sin respaldo.

## 16. Lista de verificación de entrega

-   [ ] Tres casos clínicos cumplen mínimos de hechos, evidencias y
    reglas.

-   [ ] Python consulta Prolog mediante PySwip.

-   [ ] Existen módulos de consulta y administración.

-   [ ] Toda inferencia permanece en Prolog.

-   [ ] La bitácora registra acciones.

-   [ ] El sistema explica las reglas que sustentan resultados.

-   [ ] Los medicamentos recomendados y descartados están justificados.

-   [ ] Las pruebas automatizadas pasan.

-   [ ] Dockerfile y Compose construyen y ejecutan el sistema.

-   [ ] Los datos persisten al recrear contenedores.

-   [ ] EC2 permite acceso seguro a la aplicación.

-   [ ] El despliegue se valida desde una máquina externa.

-   [ ] El repositorio no contiene secretos.

## 17. Glosario y referencias

| Término | Definición |
| --- | --- |
| API | Interfaz para solicitar funciones del sistema. |
| EC2 | Servicio AWS de máquinas virtuales. |
| Docker | Plataforma de contenedores. |
| Compose | Herramienta para definir y administrar servicios. |
| Flask | Framework web Python. |
| PySwip | Integración de Python con SWI-Prolog. |
| SWI-Prolog | Implementación del lenguaje Prolog. |
| Motor de inferencia | Componente que aplica reglas a hechos. |
| EBS | Almacenamiento en bloques de AWS. |
| Security Group | Firewall virtual de una instancia EC2. |
| Bitácora | Registro cronológico de acciones. |

-   Enunciado académico: Proyecto 1 -- Logic Detective: Diagnóstico y
    Farmacia, Laboratorio de Inteligencia Artificial 1, diciembre de
    2026.

-   Flask: https://flask.palletsprojects.com/

-   PySwip: https://pyswip.readthedocs.io/

-   SWI-Prolog: https://www.swi-prolog.org/

-   Docker: https://docs.docker.com/engine/

-   Docker Compose: https://docs.docker.com/compose/

-   Amazon EC2: https://docs.aws.amazon.com/ec2/

-   AWS Security Groups:
    https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html

## Anexo. Información que debe completarse con el repositorio final

-   URL real del repositorio, rama y commit de despliegue.

-   Versiones exactas de Python, SWI-Prolog, PySwip y Ubuntu.

-   Estructura definitiva de carpetas y módulos.

-   Inventario real de predicados Prolog y sus aridades.

-   Esquema definitivo SQLite y endpoints con parámetros y respuestas.

-   Capturas de interfaz y de EC2 desplegado.

-   Dominio, TLS, respaldo y responsables de operación.

-   Evidencia de pruebas automatizadas y despliegue.
