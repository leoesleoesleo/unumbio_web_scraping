import asyncio
from typing import Dict
from pathlib import Path
import httpx
from playwright.async_api import async_playwright


BASE_URL = "https://digitalip.cambodiaip.gov.kh"


# =========================
# 🔹 Clase 1: BrowserSession
# =========================
class BrowserSession:
    def __init__(self, base_url: str):
        self.base_url = base_url

    async def get_cookies(self) -> Dict[str, str]:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()

            page = await context.new_page()
            await page.goto(f"{self.base_url}/en/trademark-search")

            # Esperar a que la SPA cargue completamente
            await page.wait_for_timeout(5000)

            cookies = await context.cookies()

            await browser.close()

            return {cookie["name"]: cookie["value"] for cookie in cookies}

    # 🔥 Guardar HTML real renderizado
    async def save_html(self, trademark_id: str, output_path: str):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()

            page = await context.new_page()

            url = f"{self.base_url}/en/trademark-search/trademark-detail?afnb={trademark_id}&mdftyp=biblio"

            print(url)
            
            try:
                await page.goto(url, wait_until="networkidle")
                await page.wait_for_timeout(5000)

                html = await page.content()

                Path(output_path).parent.mkdir(parents=True, exist_ok=True)

                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(html)

                print(f"[HTML] ✅ Guardado en {output_path}")

            except Exception as e:
                print(f"[HTML] ❌ Error: {e}")

            await browser.close()


# =========================
# 🔹 Clase 2: TrademarkClient
# =========================
class TrademarkClient:
    def __init__(self, base_url: str, cookies: Dict[str, str]):
        self.base_url = base_url
        self.cookies = cookies

    async def download_image(self, trademark_id: str, output_path: str):
        url = f"{self.base_url}/trademark-logo/{trademark_id}?type=ts_logo_thumbnail"

        headers = {
            "User-Agent": "Mozilla/5.0",
            "Referer": f"{self.base_url}/en/trademark-search"
        }

        async with httpx.AsyncClient(
            cookies=self.cookies,
            headers=headers,
            timeout=30
        ) as client:

            response = await client.get(url)

            content_type = response.headers.get("content-type", "")
            print(f"[IMG] STATUS {response.status_code} - {trademark_id}")
            print(f"[IMG] Content-Type: {content_type}")

            if "image" in content_type:
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)

                with open(output_path, "wb") as f:
                    f.write(response.content)

                print(f"✅ Imagen guardada en {output_path}")

            else:
                print("❌ No es una imagen, respuesta:")
                print(response.text[:500])


# =========================
# 🔹 MAIN
# =========================
async def main():
    #homologacion
    #filing = "KH/49633/12"
    #filing_id = "KHT201249633"
    
    #filing = "KH/59286/14"
    #filing_id = "KHT201459286"

    filing = "KH/83498/19"
    filing_id = "KHT201983498"
    
    output_img = f"output/{filing_id}.jpg"
    output_html = f"output/{filing_id}.html"

    # 1. Obtener cookies
    browser = BrowserSession(BASE_URL)
    cookies = await browser.get_cookies()

    print("🍪 Cookies obtenidas:", cookies)

    # 1. guardar HTML
    await browser.save_html(filing_id, output_html)

    # 2. Descargar imagen
    client = TrademarkClient(BASE_URL, cookies)
    await client.download_image(filing_id, output_img)


if __name__ == "__main__":
    asyncio.run(main())