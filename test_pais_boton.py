from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

print("=" * 60)
print("TEST PAÍS DE ORIGEN Y BOTÓN GUARDAR")
print("=" * 60)

# Configurar Chrome con perfil
user_data_path = os.path.abspath("./chrome_profile")
options = Options()
options.add_argument(f"--user-data-dir={user_data_path}")
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)

try:
    print("\n1. Abre WhatsApp y navega al formulario manualmente")
    print("   - Abre Herramientas")
    print("   - Abre Catálogo")
    print("   - Click en 'Añadir artículo nuevo'")
    print("   - Rellena MANUALMENTE los campos (nombre, precio, etc.)")
    print("\n2. DEJA EL FORMULARIO ABIERTO (no lo cierres)")
    print("\n3. Presiona ENTER aquí cuando estés listo...")
    input()

    print("\n→ Buscando campo 'País de origen'...")

    # Buscar el contenedor
    try:
        country_container = driver.find_element(
            By.XPATH,
            "//span[contains(text(), 'País de origen')]/ancestor::div[@tabindex='-1']"
        )
        print("✓ Contenedor de país encontrado")

        # Scroll hacia el elemento
        print("→ Haciendo scroll al campo...")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", country_container)
        time.sleep(2)

        # Scroll adicional
        driver.execute_script("window.scrollBy(0, 300);")
        time.sleep(1)

        # Buscar el campo editable
        clickable_field = country_container.find_element(By.CSS_SELECTOR, "div[contenteditable='true']")
        print("✓ Campo editable encontrado")

        # Resaltar el elemento para verlo
        driver.execute_script("arguments[0].style.border='3px solid red'", clickable_field)

        print("\n¿VES EL CAMPO RESALTADO EN ROJO? (s/n)")
        respuesta = input().lower()

        if respuesta == 's':
            print("\n→ Intentando hacer click...")
            driver.execute_script("arguments[0].focus(); arguments[0].click();", clickable_field)
            time.sleep(3)

            print("\n¿SE ABRIÓ EL DROPDOWN? (s/n)")
            dropdown_abierto = input().lower()

            if dropdown_abierto == 's':
                print("\n→ Buscando opción Ecuador...")

                # Intentar encontrar la opción
                try:
                    ecuador_option = driver.find_element(By.XPATH, "//li[.//input[@id='EC' and @value='EC']]")
                    print("✓ Opción Ecuador encontrada")

                    driver.execute_script("arguments[0].style.border='3px solid blue'", ecuador_option)
                    print("\n¿VES LA OPCIÓN ECUADOR EN AZUL? (s/n)")
                    if input().lower() == 's':
                        driver.execute_script("arguments[0].click();", ecuador_option)
                        print("✓ Click en Ecuador ejecutado")
                        time.sleep(2)
                except Exception as e:
                    print(f"✗ No se encontró Ecuador: {e}")
            else:
                print("✗ El dropdown NO se abrió")
                print("\nDEBUG: Intentando otros selectores...")
                all_dropdowns = driver.find_elements(By.CSS_SELECTOR, "ul, .dropdown, [role='listbox']")
                print(f"Dropdowns encontrados: {len(all_dropdowns)}")
        else:
            print("✗ El campo NO está visible")

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("AHORA PROBANDO BOTÓN 'Añadir al catálogo'")
    print("=" * 60)

    time.sleep(2)

    try:
        print("\n→ Buscando botón 'Añadir al catálogo'...")

        # Probar diferentes selectores
        selectores = [
            "//button[.//div[contains(text(), 'Añadir al catálogo')]]",
            "//button[contains(., 'Añadir al catálogo')]",
            "//button[@aria-disabled='false' and contains(., 'Añadir')]"
        ]

        boton_encontrado = None
        for i, selector in enumerate(selectores, 1):
            try:
                boton = driver.find_element(By.XPATH, selector)
                print(f"✓ Botón encontrado con selector {i}")

                # Resaltar
                driver.execute_script("arguments[0].style.border='5px solid green'", boton)
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)
                time.sleep(1)

                print(f"\n¿VES EL BOTÓN RESALTADO EN VERDE? (s/n)")
                if input().lower() == 's':
                    boton_encontrado = boton
                    break
            except:
                print(f"✗ Selector {i} no funcionó")

        if boton_encontrado:
            print("\n→ Presionando botón...")
            driver.execute_script("arguments[0].click();", boton_encontrado)
            print("✓ Click ejecutado")

            time.sleep(3)
            print("\n¿SE GUARDÓ EL PRODUCTO? ¿Aparece en el catálogo? (s/n)")
            if input().lower() == 's':
                print("✓✓✓ ¡ÉXITO TOTAL!")
            else:
                print("✗ No se guardó correctamente")
        else:
            print("✗ No se encontró el botón")

    except Exception as e:
        print(f"✗ Error con botón: {e}")
        import traceback
        traceback.print_exc()

    print("\n\nPresiona ENTER para cerrar...")
    input()

finally:
    driver.quit()
