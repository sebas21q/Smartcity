# SmartCity - Gestión de Entradas en Tiempo Real

Aplicación de referencia para una maestría orientada a Smart Cities. El objetivo es
contar con un sistema completo (backend + frontend) que permita administrar eventos,
registrar entradas y visualizar métricas de aforo en tiempo real.

## Arquitectura

- **Backend**: [FastAPI](https://fastapi.tiangolo.com/) con SQLite y SQLAlchemy. Expone
  endpoints REST para gestionar eventos y entradas, además de un canal **Server-Sent
  Events (SSE)** para actualizaciones en tiempo real.
- **Frontend**: aplicación estática en HTML, CSS y JavaScript vanilla. Consume la API y
  se suscribe al stream SSE para mostrar notificaciones instantáneas.

## Funcionalidades principales

- Alta y consulta de eventos con nombre, ubicación, fecha/hora de inicio y capacidad.
- Registro de accesos por asistente y ticket.
- Cálculo automático de aforo ocupado y validación de capacidad máxima.
- Tablero visual que muestra eventos, formularios de registro y actividad en vivo.

## Requisitos

- Python 3.11+
- (Opcional) Un servidor web simple para servir el frontend, aunque puede abrirse
  directamente el archivo `frontend/index.html` en el navegador.

## Puesta en marcha del backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # En Windows usar .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

El servidor se iniciará en `http://127.0.0.1:8000`. FastAPI genera automáticamente
la documentación interactiva en `http://127.0.0.1:8000/docs`.

## Servir el frontend

Con el backend activo, basta con abrir `frontend/index.html` en el navegador. Si se
prefiere usar un servidor local para evitar restricciones de CORS, se puede ejecutar:

```bash
cd frontend
python -m http.server 5173
```

Luego abrir `http://127.0.0.1:5173` en el navegador. La aplicación consumirá la API
y mostrará las actualizaciones en vivo.

## Estructura del repositorio

```
.
├── backend
│   ├── app
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── schemas.py
│   └── requirements.txt
├── frontend
│   ├── app.js
│   ├── index.html
│   └── styles.css
└── README.md
```

## Próximos pasos sugeridos

- Incorporar autenticación y roles para operadores.
- Integrar dashboards analíticos con métricas históricas.
- Empaquetar el frontend con un framework SPA (React/Vue) si se requiere mayor
  complejidad.
- Desplegar en la nube usando contenedores y CI/CD.
