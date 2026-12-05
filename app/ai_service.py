import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.schemas import TicketEntrada, ClasificacionIA

load_dotenv()


async def clasificar_ticket_ia(ticket: TicketEntrada) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("No se encontró GEMINI_API_KEY en las variables de entorno.")

    cliente_gemini = genai.Client(api_key=api_key)

    prompt = f"""
    Eres el asistente de despacho de mantenimiento de un edificio residencial (pisos A-E, apartamentos 1-9).
    Analiza el siguiente reporte de un vecino y clasifícalo con precisión técnica:
- Ubicación: Piso {ticket.piso}, Apartamento {ticket.apartamento}
- Categoría sugerida por el vecino: {ticket.falla}
- Descripción del problema: {ticket.descripcion}
- Si la falla es nula, no aporta información relevante ni tiene sentido, clasifícala como "Otro" y asigna prioridad "Nula".
- Evalúa la totalidad del mensaje. Si en cualquier parte del texto se menciona una falla, avería o emergencia real, clasifícala según su gravedad aunque el mensaje incluya saludos, bromas o frases de prueba. Asigna 'Nula' únicamente cuando ninguna parte del texto describa un problema de mantenimiento.
    """

    respuesta = await cliente_gemini.aio.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ClasificacionIA,
            temperature=0.2
        )
    )

    return json.loads(respuesta.text)