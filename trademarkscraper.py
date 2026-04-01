import asyncio
from utils import generate_filing_id
from trademarkclient import TrademarkClient
from browsersession import BrowserSession


class TrademarkScraper:
    """
    Orquestador principal del scraping de marcas.

    Esta clase coordina todo el flujo del scraper:
    - Generación de IDs de filing
    - Reutilización de sesión (cookies)
    - Ejecución concurrente de tareas
    - Separación entre scraping con browser (HTML) y HTTP (imágenes)

    Decisión de diseño clave:
    - El browser (Playwright) se utiliza UNA sola vez para obtener cookies
      y renderizar HTML dinámico (SPA).
    - Las descargas de imágenes se realizan con HTTP puro (httpx)
      para maximizar performance.
    - Se evita abrir múltiples instancias de browser, reduciendo consumo de recursos.

    Esto cumple con:
    ✔ Minimización del uso de browser
    ✔ Reutilización de sesión
    ✔ Alto rendimiento mediante concurrencia (asyncio.gather)
    """
    def __init__(self, base_url: str):
        self.base_url = base_url

    async def process(
        self, 
        filing: str, 
        browser: BrowserSession, 
        client: TrademarkClient
    ):
        """
        param filing: Número de marca (ej: "KH/49633/12")
        param browser: Instancia reutilizada de BrowserSession
        param client: Cliente HTTP con cookies activas
        """
        filing_id = generate_filing_id(filing)

        output_img = f"output/{filing_id}.jpg"
        output_html = f"output/{filing_id}.html"

        print(f"\nProcessing {filing}")

        # Paralelizar HTML + imagen
        await asyncio.gather(
            browser.save_html(filing_id, output_html),
            client.download_image(filing_id, output_img)
        )

    async def run(self, filings: list[str]):
        """
        Método orquestador (maneja cookies UNA vez)
        Ejecuta el scraping completo para una lista de marcas.

        Flujo:
        1. Inicializa una única sesión de browser (Playwright)
        2. Obtiene cookies una sola vez
        3. Inicializa cliente HTTP con esas cookies
        4. Procesa todos los filings de forma concurrente

        param filings: Lista de números de marca
        """
        async with BrowserSession(self.base_url) as browser:
            print("Obteniendo cookies ...")
            cookies = await browser.get_cookies()
            print("Cookies obtenidas")

            client = TrademarkClient(self.base_url, cookies)

            tasks = []

            for filing in filings:
                tasks.append(self.process(filing, browser, client))

            # Ejecutar todo concurrente
            await asyncio.gather(*tasks)