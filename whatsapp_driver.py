from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import os
import time


class WhatsAppDriver:
    """
    Driver de Selenium para WhatsApp Web con persistencia de sesión.
    Mantiene la sesión guardada en un directorio de datos de usuario.
    """

    def __init__(self, user_data_dir=None, chrome_driver_path=None):
        """
        Inicializa el driver de WhatsApp.

        Args:
            user_data_dir: Ruta donde se guardará la información del navegador y sesión.
                          Por defecto usa './chrome_profile'
            chrome_driver_path: Ruta al chromedriver. Si es None, usa el del PATH
        """
        self.user_data_dir = user_data_dir or os.path.join(os.getcwd(), 'chrome_profile')
        self.chrome_driver_path = chrome_driver_path
        self.driver = None
        self.whatsapp_url = "https://web.whatsapp.com"

        # Crear directorio de perfil si no existe
        if not os.path.exists(self.user_data_dir):
            os.makedirs(self.user_data_dir)
            print(f"✓ Directorio de perfil creado: {self.user_data_dir}")

    def _setup_chrome_options(self):
        """Configura las opciones de Chrome para mantener la sesión."""
        chrome_options = Options()

        # CRÍTICO: Mantener la sesión guardada
        # Usar ruta absoluta para evitar problemas
        user_data_path = os.path.abspath(self.user_data_dir)
        chrome_options.add_argument(f"--user-data-dir={user_data_path}")

        # Opciones adicionales para estabilidad
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")

        # Para evitar que WhatsApp detecte automatización
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        return chrome_options

    def start(self):
        """Inicia el navegador Chrome con la configuración de WhatsApp."""
        try:
            print("→ Configurando Chrome...")
            chrome_options = self._setup_chrome_options()

            print("→ Iniciando navegador...")
            if self.chrome_driver_path:
                service = Service(self.chrome_driver_path)
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            else:
                self.driver = webdriver.Chrome(options=chrome_options)

            print("✓ Navegador Chrome iniciado")

            # Pequeña pausa para que Chrome se estabilice
            time.sleep(1)

            # CARGAR WHATSAPP WEB
            print(f"→ Navegando a {self.whatsapp_url}...")
            try:
                self.driver.get(self.whatsapp_url)
                print("✓ Página de WhatsApp Web cargada")
            except Exception as e:
                print(f"✗ Error al navegar: {e}")
                # Intentar de nuevo
                print("→ Reintentando...")
                time.sleep(2)
                self.driver.get(self.whatsapp_url)
                print("✓ Página cargada en segundo intento")

            time.sleep(2)  # Esperar que la página empiece a renderizar

            return True

        except WebDriverException as e:
            print(f"✗ Error al iniciar Chrome: {e}")
            print("\nAsegúrate de tener instalado:")
            print("  - Chrome browser")
            print("  - ChromeDriver (compatible con tu versión de Chrome)")
            return False
        except Exception as e:
            print(f"✗ Error inesperado: {e}")
            import traceback
            traceback.print_exc()
            return False

    def load_whatsapp(self, timeout=30):
        """
        Espera a que WhatsApp Web esté completamente cargado.

        Args:
            timeout: Tiempo máximo de espera en segundos (default: 30)

        Returns:
            bool: True si se cargó correctamente, False en caso contrario
        """
        if not self.driver:
            print("✗ El driver no está iniciado. Llama primero a start()")
            return False

        try:
            wait = WebDriverWait(self.driver, timeout)
            print("→ Esperando que WhatsApp Web cargue...")

            # Esperar a que aparezca CUALQUIER elemento principal de WhatsApp
            # Intentar múltiples selectores
            try:
                # Intento 1: Buscar el botón de Herramientas directamente (si ya hay sesión)
                wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "button[aria-label='Herramientas']"))
                )
                print("✓ Sesión ya iniciada - Botón de Herramientas visible")
                return True
            except TimeoutException:
                pass

            # Intento 2: Buscar QR o panel de chats
            try:
                wait.until(
                    EC.presence_of_element_located((By.TAG_NAME, "canvas"))
                )
                print("\n⚠ ATENCIÓN: Escanea el código QR")
                print("→ Esperando escaneo...")

                # Esperar hasta que aparezca el botón de herramientas (indica que login exitoso)
                wait_login = WebDriverWait(self.driver, 300)
                wait_login.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "button[aria-label='Herramientas']"))
                )
                print("✓ Sesión iniciada correctamente")
                return True
            except TimeoutException:
                pass

            # Intento 3: Verificar si ya está en la página principal
            time.sleep(2)
            if self.driver.find_elements(By.CSS_SELECTOR, "button[aria-label='Herramientas']"):
                print("✓ WhatsApp Web listo")
                return True

            print("✓ WhatsApp Web cargado")
            return True

        except TimeoutException:
            print(f"✗ Timeout: WhatsApp no se cargó en {timeout} segundos")
            return False
        except Exception as e:
            print(f"✗ Error al cargar WhatsApp: {e}")
            return False

    def is_logged_in(self):
        """
        Verifica si hay una sesión activa en WhatsApp Web.

        Returns:
            bool: True si está logueado, False si necesita escanear QR
        """
        if not self.driver:
            return False

        try:
            # Si existe el panel de conversaciones, está logueado
            self.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-panel-wrapper']")
            return True
        except:
            return False

    def wait_for_login(self, timeout=300):
        """
        Espera activamente a que el usuario escanee el código QR.

        Args:
            timeout: Tiempo máximo de espera en segundos (default: 300 = 5 minutos)

        Returns:
            bool: True si se completó el login, False si hubo timeout
        """
        if not self.driver:
            return False

        try:
            wait = WebDriverWait(self.driver, timeout)
            print(f"→ Esperando inicio de sesión (máximo {timeout} segundos)...")

            wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='conversation-panel-wrapper']"))
            )

            print("✓ Sesión iniciada exitosamente")
            return True

        except TimeoutException:
            print(f"✗ Timeout: No se completó el login en {timeout} segundos")
            return False

    def click_tools_button(self, timeout=10):
        """
        Espera y hace clic en el botón de Herramientas (storefront icon).

        Args:
            timeout: Tiempo máximo de espera en segundos (default: 10)

        Returns:
            bool: True si se hizo clic correctamente, False en caso contrario
        """
        if not self.driver:
            print("✗ El driver no está iniciado")
            return False

        try:
            wait = WebDriverWait(self.driver, timeout)
            print("→ Buscando botón de Herramientas...")

            # Buscar el botón por el aria-label
            tools_button = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label='Herramientas']"))
            )

            print("✓ Botón encontrado, presionando...")

            # Hacer clic en el botón
            tools_button.click()
            print("✓ Botón de Herramientas presionado")

            time.sleep(1)  # Esperar a que se cargue la sección
            return True

        except TimeoutException:
            print(f"✗ Timeout: El botón de Herramientas no apareció")
            return False
        except Exception as e:
            print(f"✗ Error al hacer clic: {e}")
            return False

    def click_catalog_button(self, timeout=10):
        """
        Espera y hace clic en el botón de Catálogo después de abrir Herramientas.

        Args:
            timeout: Tiempo máximo de espera en segundos (default: 10)

        Returns:
            bool: True si se hizo clic correctamente, False en caso contrario
        """
        if not self.driver:
            print("✗ El driver no está iniciado")
            return False

        try:
            wait = WebDriverWait(self.driver, timeout)
            print("→ Buscando botón de Catálogo...")

            # Buscar el botón por aria-label
            catalog_button = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "div[aria-label='Catálogo'][role='button']"))
            )

            print("✓ Botón de Catálogo encontrado, presionando...")

            # Hacer clic en el botón
            catalog_button.click()
            print("✓ Botón de Catálogo presionado")

            time.sleep(1)  # Esperar a que se cargue el catálogo
            return True

        except TimeoutException:
            print(f"✗ Timeout: El botón de Catálogo no apareció")
            return False
        except Exception as e:
            print(f"✗ Error al hacer clic en Catálogo: {e}")
            return False

    def click_add_item_button(self, timeout=10):
        """
        Espera y hace clic en el botón de Añadir un artículo nuevo.

        Args:
            timeout: Tiempo máximo de espera en segundos (default: 10)

        Returns:
            bool: True si se hizo clic correctamente, False en caso contrario
        """
        if not self.driver:
            print("✗ El driver no está iniciado")
            return False

        try:
            wait = WebDriverWait(self.driver, timeout)
            print("→ Buscando botón 'Añadir un artículo nuevo'...")

            # Buscar el botón por aria-label
            add_button = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label='Añadir un artículo nuevo']"))
            )

            print("✓ Botón 'Añadir un artículo nuevo' encontrado, presionando...")

            # Hacer clic en el botón
            add_button.click()
            print("✓ Botón presionado - Formulario de artículo abierto")

            time.sleep(1)  # Esperar a que se abra el formulario
            return True

        except TimeoutException:
            print(f"✗ Timeout: El botón 'Añadir un artículo nuevo' no apareció")
            return False
        except Exception as e:
            print(f"✗ Error al hacer clic: {e}")
            return False

    def get_driver(self):
        """Retorna la instancia del driver para operaciones personalizadas."""
        return self.driver

    def close(self):
        """Cierra el navegador."""
        if self.driver:
            print("→ Cerrando navegador...")
            self.driver.quit()
            print("✓ Navegador cerrado")

    def __enter__(self):
        """Soporte para uso con 'with' statement."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Soporte para uso con 'with' statement."""
        self.close()
