import time
import random
import requests
from playwright.sync_api import sync_playwright

# --- CONFIGURACIÓN ---
TELEGRAM_TOKEN = "PEGA_AQUI_TU_TOKEN"
TELEGRAM_CHAT_ID = "PEGA_AQUI_TU_CHAT_ID"

# URL de tu búsqueda (Asegúrate de copiarla con los filtros aplicados)
# Ejemplo: iPhone 12, precio max 400
WALLAPOP_URL = "https://es.wallapop.com/app/search?keywords=iphone%2012&max_sale_price=400"

# Lista para guardar los productos que ya te ha avisado (para no repetir)
productos_vistos = set()

def enviar_telegram(texto):
    """Envía un mensaje a tu Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {"chat_id": TELEGRAM_CHAT_ID, "text": texto}
    try:
        requests.post(url, data=data)
    except Exception as e:
        print(f"Error enviando Telegram: {e}")

def buscar_productos():
    with sync_playwright() as p:
        # Lanzamos el navegador. 
        # headless=True significa que no verás la ventana (modo fantasma). 
        # Pon headless=False si quieres ver qué hace el bot (útil para depurar).
        browser = p.chromium.launch(headless=True)
        
        # Configuramos un contexto para parecer un navegador real
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        print(f"🔍 Entrando a Wallapop...")
        page.goto(WALLAPOP_URL)

        # 1. GESTIÓN DE COOKIES (Crucial en Wallapop)
        try:
            # Esperamos un poco a que salga el banner
            page.wait_for_selector('#onetrust-accept-btn-handler', timeout=5000)
            page.click('#onetrust-accept-btn-handler')
            print("🍪 Cookies aceptadas.")
        except:
            print("ℹ️ No saltó el aviso de cookies o ya estaba aceptado.")

        # Esperamos a que carguen los artículos (esperamos a ver etiquetas <a> que lleven a /item/)
        try:
            page.wait_for_selector('a[href*="/item/"]', timeout=10000)
        except:
            print("⚠️ No se encontraron productos o la página tardó mucho.")
            browser.close()
            return

        # Extraemos todos los enlaces de productos visibles
        # Wallapop usa enlaces tipo: https://es.wallapop.com/item/titulo-del-producto-123456
        elementos = page.query_selector_all('a[href*="/item/"]')
        
        nuevos_encontrados = 0

        for elemento in elementos:
            url_producto = elemento.get_attribute('href')
            
            # A veces el link es relativo, lo corregimos
            if url_producto and not url_producto.startswith('http'):
                url_producto = "https://es.wallapop.com" + url_producto

            # El ID suele ser el número al final de la URL
            try:
                id_producto = url_producto.split('-')[-1]
            except:
                continue # Si falla la URL, saltamos

            # Si no lo hemos visto antes, avisamos
            if id_producto not in productos_vistos:
                # Intentamos sacar el precio y título (puede fallar si cambian el diseño)
                texto_elemento = elemento.inner_text()
                
                print(f"✅ ¡Nuevo encontrado! ID: {id_producto}")
                mensaje = f"🔥 NUEVO CHOLLO ENCONTRADO 🔥\n\n{url_producto}"
                
                enviar_telegram(mensaje)
                
                # Lo guardamos en memoria
                productos_vistos.add(id_producto)
                nuevos_encontrados += 1
        
        if nuevos_encontrados == 0:
            print("zzz No hay nada nuevo en esta vuelta.")

        browser.close()

# --- BUCLE PRINCIPAL ---
print("🤖 Bot iniciado. Pulsa Ctrl+C para detenerlo.")
enviar_telegram("🤖 El bot de Wallapop se ha iniciado correctamente.")

while True:
    try:
        buscar_productos()
    except Exception as e:
        print(f"Error en el ciclo: {e}")
    
    # Tiempo de espera aleatorio entre 5 y 10 minutos para evitar bloqueos
    # NO BAJES MUCHO ESTO o te banearán la IP
    tiempo_espera = random.randint(100, 300) 
    print(f"⏳ Esperando {tiempo_espera} segundos para la próxima búsqueda...")
    time.sleep(tiempo_espera)