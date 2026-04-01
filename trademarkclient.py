import asyncio
from typing import Dict
import httpx
from pathlib import Path


class TrademarkClient:
    def __init__(self, base_url: str, cookies: Dict[str, str]):
        self.base_url = base_url
        self.cookies = cookies

        self.headers = {
            "User-Agent": "Mozilla/5.0",
            "Referer": f"{base_url}/en/trademark-search"
        }

    async def download_image(
        self,
        trademark_id: str,
        output_path: str,
        retries: int = 3
    ) -> bool:
        """
        Descarga la imagen (logo) de una marca usando HTTP directo.

        - Se utiliza HTTP (httpx) en lugar de browser para maximizar performance.
        - Esta operación NO requiere renderizado de JavaScript.
        - Se reutilizan cookies obtenidas previamente desde el browser para mantener la sesión.

        Flujo:
        1. Construye la URL del endpoint de imagen
        2. Realiza la petición HTTP con cookies y headers adecuados
        3. Valida que la respuesta sea realmente una imagen (Content-Type)
        4. Guarda el archivo en disco
        5. Implementa reintentos en caso de fallos transitorios

        Manejo de errores:
        - Reintentos con backoff incremental
        - Validación de Content-Type para evitar guardar JSON/errores como imagen
        - No interrumpe el flujo general del scraper

        param trademark_id: ID interno de la marca (ej: "KHT201249633")
        param output_path: Ruta donde se guardará la imagen
        param retries: Número de intentos en caso de fallo
        return: True si la descarga fue exitosa, False en caso contrario
        """ 
        url = f"{self.base_url}/trademark-logo/{trademark_id}?type=ts_logo_thumbnail"

        async with httpx.AsyncClient(
            cookies=self.cookies,
            headers=self.headers,
            timeout=30
        ) as client:

            for attempt in range(1, retries + 1):
                try:
                    print(f"[IMG] {trademark_id} (attempt {attempt})")

                    response = await client.get(url)

                    content_type = response.headers.get("content-type", "")

                    # Validación: el endpoint puede devolver JSON en vez de imagen
                    # (ej: sesión inválida, protección anti-bot, endpoint caído)
                    if "image" in content_type:
                        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

                        with open(output_path, "wb") as f:
                            f.write(response.content)
                        
                        return True

                    else:
                        print(f"[IMG] No es imagen ({content_type})")

                except Exception as e:
                    print(f"[IMG] Error intento {attempt}: {e}")

                await asyncio.sleep(2 * attempt)

        print(f"[IMG] Falló definitivamente {trademark_id}")
        return False