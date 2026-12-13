# Integración Logic Detective - Python + Prolog

1. Instala dependencias del sistema (Ubuntu):
   `sudo apt update && sudo apt install swi-prolog python3-venv python3-pip`
2. Crea entorno:
   `python3 -m venv .venv && source .venv/bin/activate`
3. Instala paquetes:
   `pip install -r requirements.txt`
4. Coloca `logic_detective.pl` en esta carpeta, junto a `app.py`.
5. Ejecuta `python app.py` y abre `http://127.0.0.1:5000`.

Pruebas rápidas:
- `curl http://127.0.0.1:5000/api/health`
- `curl http://127.0.0.1:5000/api/casos`
- `curl http://127.0.0.1:5000/api/casos/caso_fiebre/investigacion`
- `curl http://127.0.0.1:5000/api/casos/caso_fiebre/diagnostico`
- `curl http://127.0.0.1:5000/api/casos/caso_fiebre/medicamentos`

Python se limita a API, interfaz, serialización y bitácora. Las deducciones siguen en Prolog.
Esta es la primera fase: el CRUD administrativo, edición persistente de hechos, autenticación,
línea temporal, Docker/Compose y CI/CD se implementan después.
