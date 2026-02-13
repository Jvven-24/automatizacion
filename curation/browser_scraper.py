import os
import asyncio
from playwright.async_api import async_playwright

class BrowserScraper:
    """Clase para extraer imágenes mediante capturas de pantalla de sitios difíciles"""
    
    def __init__(self, images_dir="banco_imagenes"):
        self.images_dir = images_dir
        if not os.path.exists(self.images_dir):
            os.makedirs(self.images_dir)

    async def take_product_screenshot(self, url, filepath):
        """Navega a la URL y toma una captura del elemento principal del producto"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
            )
            page = await context.new_page()
            
            try:
                print(f"🌐 Navegando a: {url}")
                await page.goto(url, wait_until="networkidle", timeout=45000)
                
                # Selectores comunes para e-commerce (General + Específicos de RD)
                selectors = [
                    # Corripio / Jumbo / Vtex
                    "img.vtex-render-runtime-8-x-lazyload", 
                    ".vtex-product-summary-2-x-imageNormal",
                    ".vtex-store-components-3-x-productImageTag",
                    # Otros
                    "img.main-image", 
                    ".product-image img", 
                    "#product-image", 
                    "img[data-zoom-image]", 
                    ".gallery-image img", 
                    "main img",
                    ".product-main-image img"
                ]
                
                found_element = None
                for selector in selectors:
                    element = await page.query_selector(selector)
                    if element and await element.is_visible():
                        found_element = element
                        break
                
                if found_element:
                    # Captura del elemento específico
                    await found_element.screenshot(path=filepath)
                    print(f"📸 Captura de elemento realizada: {filepath}")
                    return True
                else:
                    # Si no encuentra el elemento, captura el centro de la pantalla (generalmente está ahí)
                    await page.screenshot(path=filepath, clip={'x': 300, 'y': 100, 'width': 700, 'height': 600})
                    print(f"📸 Captura de área central realizada: {filepath}")
                    return True
                    
            except Exception as e:
                print(f"❌ Error en captura: {e}")
                return False
            finally:
                await browser.close()

def run_screenshot(url, filepath):
    """Interfaz síncrona para el scraper de navegador"""
    scraper = BrowserScraper()
    return asyncio.run(scraper.take_product_screenshot(url, filepath))

if __name__ == "__main__":
    # Prueba rápida
    # run_screenshot("https://www.google.com", "test_screenshot.png")
    pass
