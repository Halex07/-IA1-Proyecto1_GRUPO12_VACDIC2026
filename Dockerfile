FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# SWI-Prolog (incluye libswipl, necesaria para pyswip)
RUN apt-get update \
    && apt-get install -y --no-install-recommends swi-prolog-nox \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dependencias primero (aprovecha la caché)
COPY logic_detective_python_integracion/logic_detective_python/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Todo el proyecto (app + prolog/ + manuales/)
COPY . .

WORKDIR /app/logic_detective_python_integracion/logic_detective_python

EXPOSE 5000
CMD ["flask", "--app", "app", "run", "--host", "0.0.0.0", "--port", "5000"]
