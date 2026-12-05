# Clasificador Inteligente de Tickets de Soporte

Sistema de despacho y clasificación automática de fallas residenciales desarrollado con **FastAPI** e impulsado por la API de **Google Gemini** (`gemini-3.5-flash-lite`).

## Integrantes
- Alvaro Camero
- Gabriel Quintero
- Rosnery Alcalá 
- Jesús Reverón 

## Requisitos
- Docker Desktop instalado y en ejecución
- Una clave de API válida de Google Gemini (`GEMINI_API_KEY`)

## Estructura del Proyecto
```text
Proyecto clasificador de tickets/
├── app/
│   ├── __init__.py
│   ├── ai_service.py
│   ├── main.py
│   └── schemas.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── historial_fallas.json
├── index.html
├── README.md
└── requirements.txt
```

## Ejecución con Docker

1. Construir la imagen desde la carpeta raíz del proyecto:
```bash
docker build -t clasificador-tickets .
```

2. Levantar el contenedor pasando su clave de API de Gemini:
```bash
docker run -d --name mi-servidor-ia -p 8000:8000 -e GEMINI_API_KEY="SU_API_KEY_AQUI" clasificador-tickets
```

3. Endpoints disponibles:
- **Interfaz web:** `http://localhost:8000`
- **Documentación interactiva (Swagger UI):** `http://localhost:8000/docs`
- **Estado del servidor:** `GET http://localhost:8000/health`
- **Clasificar reporte:** `POST http://localhost:8000/reportar-falla`
- **Consultar historial:** `GET http://localhost:8000/historial`

### Opción rápida (sin crear archivo `.env`)
```bash
docker build -t clasificador-tickets .
docker run -d --name mi-servidor-ia -p 8000:8000 -e GEMINI_API_KEY=tu_clave_aqui clasificador-tickets