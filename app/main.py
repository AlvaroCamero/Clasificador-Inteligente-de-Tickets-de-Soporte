import json
import logging
import os
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse

from app.schemas import TicketEntrada
from app.ai_service import clasificar_ticket_ia

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("registro_sistema.log", encoding="utf-8")
    ]
)
logger = logging.getLogger("SistemaEdificio")

if not os.getenv("GEMINI_API_KEY"):
    logger.warning("GEMINI_API_KEY no detectada al iniciar (asegúrate de tenerla en .env o pasarla con -e en Docker)")

ARCHIVO_HISTORIAL = "historial_fallas.json"

app = FastAPI(
    title="Clasificador Inteligente de Tickets",
    description="Sistema de despacho residencial desarrollado con FastAPI e IA Aplicada",
    version="1.0.0"
)


def guardar_en_historial(registro: dict):
    historial = []
    if os.path.exists(ARCHIVO_HISTORIAL):
        try:
            with open(ARCHIVO_HISTORIAL, "r", encoding="utf-8") as f:
                historial = json.load(f)
        except json.JSONDecodeError:
            historial = []
    historial.append(registro)
    with open(ARCHIVO_HISTORIAL, "w", encoding="utf-8") as f:
        json.dump(historial, f, indent=4, ensure_ascii=False)


@app.exception_handler(RequestValidationError)
async def manejar_datos_invalidos(request: Request, exc: RequestValidationError):
    logger.warning(f"Intento bloqueado en Capa 1 (datos inválidos): {exc.errors()}")

    for error in exc.errors():
        if error.get("type") == "string_too_long":
            return JSONResponse(
                status_code=422,
                content={
                    "estado": "Error",
                    "mensaje": "Error: la descripción supera el límite máximo permitido de 500 caracteres. Por favor, resume un poco el reporte."
                }
            )

    return JSONResponse(
        status_code=422,
        content={
            "estado": "Error",
            "mensaje": "Error: los datos introducidos no son válidos. Verifica que el piso sea A-E, el apartamento sea 1-9 y la descripción tenga al menos 10 caracteres."
        }
    )


@app.get("/health")
def estado_servidor():
    return {"status": "online", "framework": "FastAPI"}


@app.get("/")
def servir_interfaz():
    return FileResponse("index.html")


@app.post("/reportar-falla")
async def procesar_ticket(ticket: TicketEntrada):
    logger.info(f"Capa 1 superada -> Piso {ticket.piso}, Apto {ticket.apartamento} | Reportado: {ticket.falla}")

    try:
        resultado_ia = await clasificar_ticket_ia(ticket)
    except Exception as e:
        logger.error(f"Fallo al conectar con Gemini: {str(e)}")
        raise HTTPException(
            status_code=502,
            detail="Error interno al comunicarse con el servicio de clasificación IA."
        )

    if resultado_ia["prioridad"] == "Nula":
        logger.warning(f"Ticket nulo rechazado en Piso {ticket.piso} Apto {ticket.apartamento}")
        raise HTTPException(
            status_code=400,
            detail="No pudimos identificar una falla de mantenimiento en tu mensaje. Por favor, describe con más detalle qué ocurrió para asignar un técnico."
        )

    ticket_completo = {
        "id_ticket": f"TKT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "fecha_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ubicacion": f"Piso {ticket.piso} - Apto {ticket.apartamento}",
        "reporte_original": ticket.model_dump(),
        "clasificacion_ia": resultado_ia
    }

    guardar_en_historial(ticket_completo)
    logger.info(f"Ticket {ticket_completo['id_ticket']} clasificado como {resultado_ia['categoria_oficial']} [{resultado_ia['prioridad']}]")

    return {
        "estado": "Procesado",
        "ticket": ticket_completo
    }


@app.get("/historial")
def consultar_historial():
    if not os.path.exists(ARCHIVO_HISTORIAL):
        return {"total_tickets": 0, "tickets": []}
    with open(ARCHIVO_HISTORIAL, "r", encoding="utf-8") as f:
        datos = json.load(f)
    return {"total_tickets": len(datos), "tickets": datos}