import asyncio
from typing import Dict
from pathlib import Path
from playwright.async_api import async_playwright


class BrowserSession:
    """
    Gestiona la interacción con el navegador mediante Playwright.

    Para:
    - Inicializar un contexto de navegador real cuando es estrictamente necesario.
    - Obtener cookies válidas de sesión desde la aplicación (SPA).
    - Renderizar y capturar HTML dinámico que no está disponible vía HTTP directo.

    Decisión de diseño (performance):
    - El navegador SOLO se usa para:
        1. Obtener cookies iniciales de sesión.
        2. Renderizar páginas dinámicas (HTML real).
    - Se evita su uso para descarga de imágenes u operaciones simples,
      las cuales se resuelven con HTTP puro (más eficiente).

    Manejo de sesión:
    - Las cookies obtenidas aquí se reutilizan en el cliente HTTP (httpx),
      evitando múltiples instancias de navegador.
    """
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.browser = None
        self.context = None

    async def __aenter__(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=True)
        self.context = await self.browser.new_context()
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.browser.close()
        await self.playwright.stop()

    async def get_cookies(self) -> Dict[str, str]:
        """
        Obtiene las cookies de sesión necesarias para autenticarse
        contra los endpoints protegidos del sitio.

        Flujo:
        1. Abre el navegador en modo headless.
        2. Navega al buscador principal (SPA).
        3. Espera a que la aplicación cargue completamente.
        4. Extrae las cookies del contexto.
        5. Retorna las cookies como diccionario (compatible con httpx).

        Nota:
        - Este método es costoso (usa browser), por lo que debe llamarse
          una sola vez y reutilizar su resultado.
        """
        page = await self.context.new_page()
        await page.goto(f"{self.base_url}/en/trademark-search")

        await page.wait_for_timeout(5000)

        cookies = await self.context.cookies()

        return {cookie["name"]: cookie["value"] for cookie in cookies}

    async def save_html(
        self, 
        trademark_id: str, 
        output_path: str, 
        retries: int = 3
    ):
        """
        Renderiza y guarda el HTML real de la página de detalle de una marca.

        Para:
        - El sitio es una SPA (Single Page Application).
        - El HTML completo NO está disponible mediante requests HTTP simples.
        - Se requiere un navegador para ejecutar JavaScript y obtener el DOM final.

        Args:
            trademark_id (str): ID interno de la marca (ej: KHT201249633)
            output_path (str): Ruta donde se guardará el HTML

        Flujo:
        1. Construye la URL de detalle de la marca.
        2. Navega a la página con Playwright.
        3. Espera a que la red esté inactiva (`networkidle`).
        4. Extrae el HTML renderizado.
        5. Guarda el contenido en disco.

        Manejo de errores:
        - Captura excepciones de navegación (timeouts, aborts, etc.)
        - Registra errores sin detener el flujo del scraper

        Performance:
        - Solo usar este método cuando realmente se necesite el HTML renderizado.
        - Evitar llamadas innecesarias, ya que implica uso de navegador.

        Output:
            Archivo HTML guardado en la ruta especificada.
        """
        url = f"{self.base_url}/en/trademark-search/trademark-detail?afnb={trademark_id}&mdftyp=biblio"

        for attempt in range(1, retries + 1):
            page = await self.context.new_page()

            try:
                print(f"[HTML] Fetching {trademark_id} (attempt {attempt})")

                await page.goto(url, wait_until="networkidle", timeout=30000)
                await page.wait_for_timeout(3000)

                html = await page.content()

                Path(output_path).parent.mkdir(parents=True, exist_ok=True)

                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(html)

                print(f"[HTML] Guardado en {output_path}")
                return True

            except Exception as e:
                print(f"[HTML] Error intento {attempt}: {e}")

                if attempt == retries:
                    print(f"[HTML] Falló definitivamente {trademark_id}")
                    return False

                await asyncio.sleep(2 * attempt)  # backoff

            finally:
                await page.close()