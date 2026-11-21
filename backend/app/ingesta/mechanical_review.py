"""Visual reading of a single technical sheet through the local Codex login."""
import base64
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.app.agente.config import ProviderSettings
from backend.app.agente.provider import ProviderError


class SheetReading(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    tipo: Literal["plano de pieza", "conjunto", "implantación", "ficha técnica", "proceso", "otra"]
    resumen: str = Field(min_length=1, max_length=1000)
    elementos: list[str] = Field(max_length=128)
    datos_legibles: list[str] = Field(max_length=128)
    limitaciones: list[str] = Field(max_length=32)


def read_sheet(preview: Path, page_number: int, model: str) -> SheetReading:
    from tools.codex_subscription_provider import CodexSubscriptionProvider

    provider = CodexSubscriptionProvider(
        ProviderSettings(None, model),
        instructions=(
            "Lee la lámina industrial en español. Identifica su propósito y los elementos "
            "visibles. Para el tipo de lámina atiende al contenido principal: vistas y "
            "secciones de una pieza corresponden a plano de pieza; una secuencia de "
            "operaciones, a proceso; un útil con varios componentes, a conjunto. "
            "En datos_legibles transcribe solo etiquetas, cotas o referencias "
            "legibles con sus unidades originales. Indica qué detalle o escala falta. "
            "No extrapoles dimensiones, materiales ni instrucciones de fabricación. "
            "Resume en dos frases y selecciona como máximo ocho entradas representativas "
            "por lista. Omite contactos, pies de página y listas de operaciones. "
            "Devuelve la lectura con registrar_lectura."
        ),
    )
    try:
        encoded = base64.b64encode(preview.read_bytes()).decode("ascii")
        result = provider.create_response(
            input_items=[{"role": "user", "content": [
                {"type": "input_text", "text": f"Interpreta la página {page_number} adjunta."},
                {"type": "input_image", "image_url": "data:image/png;base64," + encoded},
            ]}],
            tools=[{"name": "registrar_lectura", "description": "Registra la lectura de la página.",
                    "parameters": SheetReading.model_json_schema()}],
            previous_response_id=None, timeout_s=150,
        )
        if len(result.tool_calls) != 1 or result.tool_calls[0].name != "registrar_lectura":
            raise ProviderError("codex_invalid_sheet_response")
        return SheetReading.model_validate_json(result.tool_calls[0].arguments_json)
    finally:
        provider.close()
