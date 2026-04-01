import asyncio
from playwright.async_api import async_playwright


TARGET_URL = "https://digitalip.cambodiaip.gov.kh/en/trademark-search"


async def log_request(request):
    print("\n--- REQUEST ---")
    print("URL:", request.url)
    print("METHOD:", request.method)

    headers = request.headers
    if "content-type" in headers:
        print("CONTENT-TYPE:", headers["content-type"])

    post_data = request.post_data
    if post_data:
        print("PAYLOAD:", post_data)


async def log_response(response):
    try:
        url = response.url
        status = response.status

        # Solo loguear APIs (evitar ruido de imágenes, css, etc.)
        if "api" in url or "search" in url or "trademark" in url:
            print("\n=== RESPONSE ===")
            print("URL:", url)
            print("STATUS:", status)

            # Opcional: inspeccionar JSON
            content_type = response.headers.get("content-type", "")
            if "application/json" in content_type:
                data = await response.json()
                print("JSON PREVIEW:", str(data)[:500])

    except Exception as e:
        print("Error leyendo response:", e)


async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # visible para debug
        context = await browser.new_context()

        page = await context.new_page()

        # Hooks de red
        page.on("request", log_request)
        page.on("response", log_response)

        await page.goto(TARGET_URL)

        print("\n👉 Interactúa manualmente en el navegador:")
        print("1. Escribe un Filing Number (ej: KH/49633/12)")
        print("2. Presiona buscar")
        print("3. Observa logs en consola\n")

        # Mantener abierto
        await page.wait_for_timeout(60000)

        await browser.close()


if __name__ == "__main__":
    asyncio.run(run())