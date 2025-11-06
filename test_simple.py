from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

print("=" * 60)
print("TEST SIMPLE - Verificando Selenium")
print("=" * 60)

try:
    print("\n1. Creando opciones de Chrome...")
    options = Options()
    options.add_argument("--start-maximized")

    print("2. Iniciando Chrome...")
    driver = webdriver.Chrome(options=options)

    print("3. Chrome abierto exitosamente")
    print("4. Navegando a WhatsApp Web...")

    driver.get("https://web.whatsapp.com")

    print("5. ✓ ÉXITO! WhatsApp Web cargado")
    print("\nDeja el navegador abierto por 30 segundos para verificar...")

    time.sleep(30)

    print("\n6. Cerrando navegador...")
    driver.quit()
    print("7. ✓ Test completado exitosamente")

except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
    print("\n¿Tienes ChromeDriver instalado?")
    print("Descárgalo de: https://googlechromelabs.github.io/chrome-for-testing/")
