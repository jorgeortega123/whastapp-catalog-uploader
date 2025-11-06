from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

print("TEST DEL BOTÓN DE HERRAMIENTAS")
print("=" * 60)

# Configurar Chrome SIN perfil para evitar conflictos
options = Options()
options.add_argument("--start-maximized")

# Iniciar Chrome
print("1. Iniciando Chrome...")
driver = webdriver.Chrome(options=options)

# Cargar WhatsApp
print("2. Cargando WhatsApp Web...")
driver.get("https://web.whatsapp.com")
time.sleep(5)

print("3. Buscando el botón de Herramientas...")
print("\nProbando diferentes selectores:\n")

# Selector 1: Por aria-label
try:
    btn = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Herramientas']")
    print("✓ Selector 1 funcionó: button[aria-label='Herramientas']")
    print(f"  Botón encontrado: {btn.is_displayed()}, clickeable: {btn.is_enabled()}")
    btn.click()
    print("✓✓✓ BOTÓN PRESIONADO EXITOSAMENTE ✓✓✓")
    time.sleep(30)
    driver.quit()
    exit(0)
except Exception as e:
    print(f"✗ Selector 1 falló: {e}")

# Selector 2: Por data-icon
try:
    btn = driver.find_element(By.CSS_SELECTOR, "[data-icon='storefront']")
    parent_button = btn.find_element(By.XPATH, "./ancestor::button")
    print("✓ Selector 2 funcionó: [data-icon='storefront'] + ancestor button")
    print(f"  Botón encontrado: {parent_button.is_displayed()}, clickeable: {parent_button.is_enabled()}")
    parent_button.click()
    print("✓✓✓ BOTÓN PRESIONADO EXITOSAMENTE ✓✓✓")
    time.sleep(30)
    driver.quit()
    exit(0)
except Exception as e:
    print(f"✗ Selector 2 falló: {e}")

# Selector 3: Todos los botones
try:
    buttons = driver.find_elements(By.TAG_NAME, "button")
    print(f"\n📊 Total de botones en la página: {len(buttons)}")

    for i, btn in enumerate(buttons):
        aria_label = btn.get_attribute("aria-label")
        if aria_label:
            print(f"  Botón {i}: aria-label='{aria_label}'")
            if "herramienta" in aria_label.lower() or "tools" in aria_label.lower() or "storefront" in str(btn.get_attribute("innerHTML")).lower():
                print(f"  ✓ ENCONTRADO! Presionando...")
                btn.click()
                print("✓✓✓ BOTÓN PRESIONADO EXITOSAMENTE ✓✓✓")
                time.sleep(30)
                driver.quit()
                exit(0)
except Exception as e:
    print(f"✗ Selector 3 falló: {e}")

print("\n❌ NO SE ENCONTRÓ EL BOTÓN")
print("\nEspera 30 segundos para que puedas ver la página y encontrar el botón manualmente...")
time.sleep(30)
driver.quit()
