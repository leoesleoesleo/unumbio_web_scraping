# PRUEBA TÉCNICA WEB SCRAPING
Scraper asíncrono para extraer imágenes y HTML de marcas desde Cambodia IP, optimizado con Playwright y HTTP para máximo rendimiento.
Por: Leonardo Patiño Rodriguez
## &nbsp; [![pyVersion37](https://img.shields.io/badge/python-3.10.12-blue.svg)](https://www.python.org/download/releases/3.10/)

## Manual de instalación

- Clonar repositorio
	```
	git clone https://github.com/leoesleoesleo/03_project_.git
	```

- Crear entorno virtual
   Ejemplo virtualenv Linux
    ```
	pip install virtualenv
	```
	```
	python3 -m venv scraping_env
	```
	```
	source scraping_env/bin/activate
	```	

- Navegar hasta la carpeta del proyecto en la carpeta requirements para instalar dependencias
    ```
    pip install -r requirements.txt
    ```

- Ejecutar el programa
    ```
   python3 main.py  
    ``` 

## Características
- Descarga de imágenes de marcas (HTTP puro)
- Captura de HTML renderizado (Playwright)
- Manejo de cookies de sesión
- Ejecución asíncrona (`async/await`)
- Paralelización de tareas
- Manejo básico de errores

## Output
```python
output/
 ├── KHT201249633.jpg   # Imagen
 └── KHT201249633.html  # HTML renderizado
```

## Decisiones técnicas

- Browser solo cuando es necesario
  - Obtener cookies
  - Renderizar HTML (SPA)

- HTTP para operaciones livianas
  - Descarga de imágenes con httpx

- Reutilización de cookies
  - Se obtienen una sola vez

- Paralelismo
  - HTML + imagen en paralelo (asyncio.gather)

---

## Consideraciones

- El sitio es una SPA (requiere navegador para HTML)
- Algunas respuestas pueden devolver JSON en vez de imagen
- Dependencia de la disponibilidad del sitio

---

## Estructura
```python
├── main.py
├── browsersession.py
├── trademarkclient.py
├── scraper.py
├── utils.py
└── output/
```

---

## Proceso de pensamiento

Para abordar el problema se siguió un enfoque iterativo basado en exploración, pruebas y optimización.

### 1. Exploración inicial del sitio (análisis de red)
En una primera etapa se utilizó Playwright como herramienta de inspección para entender cómo funciona internamente el sitio.

Se implementó un script que intercepta tráfico de red:

```python
page.on("request", log_request)
page.on("response", log_response)
```

### Esto permitió observar:

-URLs reales consumidas por la SPA
-Métodos HTTP (GET/POST)
-Payloads enviados
-Respuestas JSON de los endpoints

### Además, se filtraron solo endpoints relevantes:
```python
if "api" in url or "search" in url or "trademark" in url:
```

### Y se inspeccionaban parcialmente las respuestas:
```python
data = await response.json()
print("JSON PREVIEW:", str(data)[:500])
```
Este enfoque fue clave para entender cómo el frontend obtiene los datos sin depender del HTML visible.

### 2. Análisis del comportamiento del sitio
A partir de la exploración se identificó que:

-Es una SPA (Single Page Application).
-El contenido no está en el HTML inicial.
-La información se obtiene mediante APIs internas.
-Las imágenes requieren cookies de sesión válidas.

### 3. Identificación de endpoints
Se descubrió que:

-Las imágenes se obtienen desde /trademark-logo/...
-Este endpoint depende de cookies activas
-Si la sesión no es válida, responde JSON en lugar de imagen

#### Para más información consultar la carpeta scanning donde se encuentra los primeros pasos para la implementación del programa.

### 4. Decisión: uso de navegador vs HTTP

Se evaluó qué operaciones requieren navegador:

-Playwright (browser):
-Obtener cookies desde la SPA
-Renderizar HTML real
-HTTP (httpx):
-Descargar imágenes
-Operaciones livianas y repetitivas

Esto permitió minimizar el uso del navegador y optimizar el rendimiento.

### 4. Decisión: uso de navegador vs HTTP

Se evaluó qué operaciones requieren navegador:

-Playwright (browser):
-Obtener cookies desde la SPA
-Renderizar HTML real
-HTTP (httpx):
-Descargar imágenes
-Operaciones livianas y repetitivas

Esto permitió minimizar el uso del navegador y optimizar el rendimiento.

### 6. Procesamiento asíncrono

-Se implementó async/await para mejorar performance.
-Se utilizó paralelismo:
```python
await asyncio.gather(
    browser.save_html(...),
    client.download_image(...)
)
```

### 7. Manejo de errores

Durante las pruebas se detectaron:

-Respuestas JSON en lugar de imagen
-Errores de navegación (timeouts, aborts)

Se implementaron:

-Validación de Content-Type
-Manejo de excepciones
-Logs informativos

### 7. Manejo de errores

Durante las pruebas se detectaron:

-Respuestas JSON en lugar de imagen
-Errores de navegación (timeouts, aborts)

Se implementaron:

-Validación de Content-Type
-Manejo de excepciones
-Logs informativos


### 8. Estructura del código

Se separaron responsabilidades:

-BrowserSession → navegador
-TrademarkClient → HTTP
-Scraper → orquestación

### Mejoras Futuras

Por limitaciones de tiempo, se identifican las siguientes mejoras para fortalecer la solución:

- **Arquitectura**
  - Migrar a una estructura basada en Clean Architecture para desacoplar dominio, casos de uso e infraestructura.

- **Pruebas**
  - Implementar pruebas unitarias y de integración (mock de HTTP y browser).

- **Calidad de código**
  - Incorporar linters y formateadores (flake8, black, isort).
  - Tipado estricto con `mypy`.

- **Robustez**
  - Añadir sistema de reintentos (retries) y manejo de backoff.
  - Mejorar el manejo de errores y logging estructurado.

- **Performance**
  - Reutilización de sesiones HTTP (connection pooling).
  - Control de concurrencia (rate limiting).

- **Configuración**
  - Externalizar variables (URLs, timeouts) mediante archivos de configuración o variables de entorno.

#### Estas mejoras permitirían llevar la solución a un nivel más cercano a producción.

### Conclusión

La solución se diseñó con foco en eficiencia:

-Uso mínimo del navegador.
-HTTP para operaciones rápidas.
-Reutilización de sesión.
-Ejecución concurrente.

