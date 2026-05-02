import httpx
import time
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
import logging

# Configuración de logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LLM Proxy API",
    description="Proxy para la generación de tests unitarios con observabilidad",
    version="0.3.0"
)

from pydantic import BaseModel, ConfigDict, Field

class CodeRequest(BaseModel):
    model_config = ConfigDict(frozen=True)
    lenguaje: str = Field(min_length=1)
    codigo: str = Field(min_length=1)

OLLAMA_URL = "http://localhost:11434/api/generate"
SYSTEM_PROMPT = (
    "Eres un generador de pruebas unitarias. Identifica la librería estándar "
    "para el lenguaje dado. Devuelve ÚNICAMENTE el código de la prueba, "
    "sin saludos, sin explicaciones ni prosa adicional."
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print(f"--- ERROR DETALLADO EN EL SERVIDOR ---")
    print(f"Tipo: {type(exc).__name__}")
    print(f"Mensaje: {str(exc)}")
    print(f"--------------------------------------")
    return JSONResponse(
        status_code=500,
        content={
            "message": "Error interno del servidor o motor de inferencia no disponible",
            "detail": str(exc)
        }
    )

@app.post("/api/generate-test")
async def generate_test(request: CodeRequest):
    start_time = time.perf_counter()
    status = "Fallo"
    
    try:
        payload = {
            "model": "gemma4:e2b",
            "prompt": f"Lenguaje: {request.lenguaje}\nCódigo a testear:\n{request.codigo}",
            "system": SYSTEM_PROMPT,
            "stream": False,
            "options": {"temperature": 0.0}
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(OLLAMA_URL, json=payload, timeout=120.0)
            response.raise_for_status()
            
            result = response.json()
            test_code = result.get("response", "").strip()

            if not test_code or len(test_code) < 15:
                raise ValueError("Respuesta del modelo inválida o demasiado corta")

            status = "Éxito"
            return {
                "status": "success",
                "test_code": test_code,
                "model": "gemma4:e2b"
            }

    finally:
        end_time = time.perf_counter()
        latency_ms = (end_time - start_time) * 1000
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Log con el formato exacto solicitado
        print(f"{timestamp} | {request.lenguaje} | {latency_ms:.2f} ms | {status}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
