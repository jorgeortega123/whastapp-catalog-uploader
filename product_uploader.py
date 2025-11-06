import json
import os
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
import time


class ProductUploader:
    """
    Clase para subir productos desde un JSON al catálogo de WhatsApp Business.
    """

    def __init__(self, driver, uploaded_products_file="uploaded_products.txt"):
        """
        Inicializa el uploader.

        Args:
            driver: Instancia del WebDriver de Selenium
            uploaded_products_file: Ruta al archivo que almacena los IDs de productos ya subidos
        """
        self.driver = driver
        self.uploaded_products_file = uploaded_products_file
        self.uploaded_ids = self._load_uploaded_ids()

    def _load_uploaded_ids(self):
        """Carga los IDs de productos ya subidos desde el archivo."""
        if os.path.exists(self.uploaded_products_file):
            with open(self.uploaded_products_file, 'r', encoding='utf-8') as f:
                return set(line.strip() for line in f if line.strip())
        return set()

    def _save_uploaded_id(self, product_id):
        """Guarda un ID de producto en el archivo de productos subidos."""
        with open(self.uploaded_products_file, 'a', encoding='utf-8') as f:
            f.write(f"{product_id}\n")
        self.uploaded_ids.add(product_id)
        print(f"  → ID '{product_id}' guardado en {self.uploaded_products_file}")

    def is_product_uploaded(self, product_id):
        """Verifica si un producto ya fue subido."""
        return product_id in self.uploaded_ids

    def load_products_from_json(self, json_path):
        """
        Carga los productos desde un archivo JSON.

        Args:
            json_path: Ruta al archivo JSON con los productos

        Returns:
            list: Lista de productos
        """
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                products = json.load(f)
            print(f"✓ Cargados {len(products)} productos desde {json_path}")
            return products
        except Exception as e:
            print(f"✗ Error al cargar productos: {e}")
            return []

    def fill_product_name(self, name, timeout=10):
        """Rellena el campo de nombre del producto."""
        try:
            wait = WebDriverWait(self.driver, timeout)

            # Buscar específicamente el campo de nombre usando el label
            name_label = wait.until(
                EC.presence_of_element_located((By.XPATH, "//span[contains(text(), 'Nombre') and contains(@class, '_alcv')]"))
            )

            # Obtener el contenedor del campo
            container = name_label.find_element(By.XPATH, "./ancestor::div[@tabindex='-1']")

            # Buscar el campo editable dentro del contenedor
            name_field = container.find_element(By.CSS_SELECTOR, "div[aria-label='Nombre'][contenteditable='true']")

            name_field.click()
            time.sleep(0.3)
            name_field.send_keys(name)
            print(f"  ✓ Nombre: {name}")
            return True
        except Exception as e:
            print(f"  ✗ Error al rellenar nombre: {e}")
            import traceback
            traceback.print_exc()
            return False

    def fill_product_price(self, price, timeout=10):
        """Rellena el campo de precio del producto."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            # Buscar el campo de precio por aria-label
            price_field = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[aria-label='Precio'][contenteditable='true']"))
            )
            price_field.click()
            time.sleep(0.3)
            price_field.send_keys(str(price))
            print(f"  ✓ Precio: ${price}")
            return True
        except Exception as e:
            print(f"  ✗ Error al rellenar precio: {e}")
            return False

    def fill_product_sale_price(self, sale_price, timeout=10):
        """Rellena el campo de precio de oferta."""
        try:
            # El precio de oferta está deshabilitado por defecto, primero hay que habilitarlo
            # Por ahora lo saltamos
            print(f"  ⚠ Precio de oferta omitido (campo deshabilitado)")
            return True
        except Exception as e:
            print(f"  ✗ Error al rellenar precio de oferta: {e}")
            return False

    def fill_product_description(self, description, timeout=10):
        """Rellena el campo de descripción del producto."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            # Buscar el campo de descripción por aria-label
            desc_field = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[aria-label='Descripción'][contenteditable='true']"))
            )
            desc_field.click()
            time.sleep(0.3)
            desc_field.send_keys(description)
            print(f"  ✓ Descripción: {description[:50]}...")
            return True
        except Exception as e:
            print(f"  ✗ Error al rellenar descripción: {e}")
            return False

    def fill_product_link(self, product_name, timeout=10):
        """Rellena el enlace del producto."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            # Construir el enlace con el nombre del producto
            link = f"https://www.jandrea.art/buscar?query={product_name}"

            # Buscar el campo de enlace por aria-label
            link_field = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[aria-label='Enlace'][contenteditable='true']"))
            )
            link_field.click()
            time.sleep(0.3)
            link_field.send_keys(link)
            print(f"  ✓ Enlace: {link}")
            return True
        except Exception as e:
            print(f"  ✗ Error al rellenar enlace: {e}")
            return False

    def fill_product_code(self, code, timeout=10):
        """Rellena el código del artículo."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            # Buscar el campo de código por aria-label
            code_field = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[aria-label='Código del artículo'][contenteditable='true']"))
            )
            code_field.click()
            time.sleep(0.3)
            code_field.send_keys(code)
            print(f"  ✓ Código: {code}")
            return True
        except Exception as e:
            print(f"  ✗ Error al rellenar código: {e}")
            return False

    def fill_country_of_origin(self, country_code="EC", timeout=10):
        """
        Selecciona el país de origen desde el dropdown.
        """
        try:
            time.sleep(1)
            print(f"  → Buscando el contenedor scrollable del formulario...")

            # Primero, buscar el contenedor principal que tiene overflow
            # Este es el elemento que realmente necesita hacer scroll
            scrollable_containers = self.driver.find_elements(
                By.XPATH,
                "//div[contains(@style, 'overflow')]"
            )

            print(f"  → Encontrados {len(scrollable_containers)} contenedores con overflow")

            # Intentar encontrar el contenedor principal del formulario
            # Buscar el div que contiene el span "País de origen"
            print(f"  → Buscando campo 'País de origen'...")

            country_span = self.driver.find_element(
                By.XPATH,
                "//span[contains(text(), 'País de origen')]"
            )

            # Obtener el contenedor scrollable más cercano
            scrollable_parent = self.driver.execute_script("""
                function findScrollableParent(element) {
                    let parent = element.parentElement;
                    while (parent) {
                        const overflow = window.getComputedStyle(parent).overflow;
                        const overflowY = window.getComputedStyle(parent).overflowY;
                        if (overflow === 'auto' || overflow === 'scroll' ||
                            overflowY === 'auto' || overflowY === 'scroll') {
                            return parent;
                        }
                        parent = parent.parentElement;
                    }
                    return null;
                }
                return findScrollableParent(arguments[0]);
            """, country_span)

            if scrollable_parent:
                print(f"  → Contenedor scrollable encontrado, haciendo scroll...")
                # Scroll dentro del contenedor específico
                self.driver.execute_script(
                    "arguments[0].scrollTop = arguments[0].scrollHeight;",
                    scrollable_parent
                )
                time.sleep(1)
            else:
                print(f"  → No se encontró contenedor scrollable, usando scroll de ventana...")
                # Fallback: scroll de la ventana completa
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)

            # Ahora buscar el contenedor del campo
            print(f"  → Buscando contenedor del campo...")
            country_container = self.driver.find_element(
                By.XPATH,
                "//span[contains(text(), 'País de origen')]/ancestor::div[@tabindex='-1']"
            )

            # Scroll al elemento específico
            print(f"  → Haciendo scroll al elemento...")
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", country_container)
            time.sleep(1)

            print(f"  → NUEVO ENFOQUE: Buscando por el texto 'País de origen'...")

            # Buscar el span que contiene el texto "País de origen"
            country_label = self.driver.find_element(
                By.XPATH,
                "//span[contains(text(), 'País de origen')]"
            )

            print(f"  → Label 'País de origen' encontrado, haciendo click...")

            # Click en el label
            actions = ActionChains(self.driver)
            actions.move_to_element(country_label).click().perform()
            time.sleep(2)

            print(f"  → Click en 'País de origen' ejecutado. Esperando dropdown...")

            print(f"  → Buscando label Ecuador (for='EC') en dropdown...")

            # Buscar el label de Ecuador con for="EC"
            wait = WebDriverWait(self.driver, timeout)
            ecuador_label = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "label[for='EC']"))
            )

            print(f"  → Label Ecuador encontrado, haciendo click...")

            # Click en el label de Ecuador
            ecuador_label.click()
            time.sleep(1)
            self.driver.execute_script("arguments[0].click();", ecuador_label)
            time.sleep(2)

            print(f"  → Ecuador seleccionado, buscando botón Guardar...")

            # Ahora buscar y presionar el botón "Guardar"
            guardar_button = wait.until(
                EC.element_to_be_clickable((By.XPATH, "//button[.//div[contains(text(), 'Guardar')]]"))
            )

            print(f"  → Botón Guardar encontrado, haciendo click...")

            # Click en Guardar con ActionChains
            actions = ActionChains(self.driver)
            actions.move_to_element(guardar_button).click().perform()
            time.sleep(2)

            print(f"  ✓ País de origen: Ecuador seleccionado y guardado")
            return True

        except Exception as e:
            print(f"  ✗ Error: {e}")
            import traceback
            traceback.print_exc()
            return False

    def upload_product_images(self, image_paths, timeout=10):
        """
        Sube las imágenes del producto.

        Args:
            image_paths: Lista de rutas a las imágenes
        """
        try:
            print(f"  → Procesando rutas de imágenes...")

            # Convertir las rutas a absolutas y validar
            abs_paths = []
            for path in image_paths:
                # Normalizar la ruta
                clean_path = path.strip()

                if not os.path.isabs(clean_path):
                    abs_path = os.path.abspath(clean_path)
                else:
                    abs_path = clean_path

                # Normalizar separadores de Windows
                abs_path = abs_path.replace('/', '\\')

                print(f"    Buscando: {abs_path}")

                if os.path.exists(abs_path):
                    abs_paths.append(abs_path)
                    print(f"    ✓ Encontrada: {os.path.basename(abs_path)}")
                else:
                    print(f"    ✗ NO existe: {abs_path}")

            if not abs_paths:
                print(f"  ⚠ No se encontraron imágenes válidas")
                print(f"  ⚠ Verifica que la carpeta 'assets/fotos/' existe en tu proyecto")
                return False

            print(f"  → Subiendo {len(abs_paths)} imagen(es) al formulario...")

            # Subir una por una (más confiable que todas juntas)
            for i, img_path in enumerate(abs_paths, 1):
                print(f"    [{i}/{len(abs_paths)}] Subiendo {os.path.basename(img_path)}...")

                # Buscar el input de archivos CADA VEZ (para evitar problemas de estado)
                try:
                    file_input = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file'][accept='image/*'][multiple]"))
                    )

                    # Enviar la ruta de la imagen
                    file_input.send_keys(img_path)
                    print(f"      ✓ Imagen enviada")
                    time.sleep(2)  # Pausa entre cada imagen para que se procese

                except Exception as e:
                    print(f"      ✗ Error al subir imagen: {e}")
                    # Intentar continuar con la siguiente imagen

            print(f"  ✓ Proceso de subida completado")
            time.sleep(2)  # Esperar a que se procesen todas
            return True

        except Exception as e:
            print(f"  ✗ Error al subir imágenes: {e}")
            import traceback
            traceback.print_exc()
            return False

    def save_product(self, timeout=15):
        """Presiona el botón 'Añadir al catálogo'."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            print("  → Buscando botón 'Añadir al catálogo'...")

            # Buscar el botón por el texto "Añadir al catálogo"
            save_button = wait.until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    "//button[.//div[contains(text(), 'Añadir al catálogo')]]"
                ))
            )

            print("  → Botón 'Añadir al catálogo' encontrado, haciendo scroll...")

            # Scroll al botón
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", save_button)
            time.sleep(1)

            print("  → Presionando botón 'Añadir al catálogo'...")

            # Click con ActionChains
            actions = ActionChains(self.driver)
            actions.move_to_element(save_button).click().perform()
            time.sleep(2)

            print("  ✓ Botón 'Añadir al catálogo' presionado")
            print("  → Esperando a que el producto se agregue al catálogo...")

            # Esperar a que el botón desaparezca (indica que se cerró el formulario)
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.invisibility_of_element_located((
                        By.XPATH,
                        "//button[.//div[contains(text(), 'Añadir al catálogo')]]"
                    ))
                )
                print("  ✓ Formulario cerrado - Producto agregado exitosamente")
            except:
                print("  ⚠ El formulario aún está visible, esperando más tiempo...")
                time.sleep(5)

            # Esperar adicional para asegurar que todo se guardó
            time.sleep(3)

            print("  ✓✓✓ PRODUCTO GUARDADO EN EL CATÁLOGO ✓✓✓")
            return True

        except Exception as e:
            print(f"  ✗ Error con el botón: {e}")
            import traceback
            traceback.print_exc()
            return False

    def upload_product(self, product, images_base_path="./"):
        """
        Sube un producto completo al catálogo.

        Args:
            product: Diccionario con los datos del producto
            images_base_path: Ruta base donde están las imágenes

        Returns:
            bool: True si se subió correctamente
        """
        product_id = product.get('identificador', '')
        product_title = product.get('title', 'Sin nombre')

        print(f"\n→ Verificando producto: {product_title} (ID: {product_id})")

        # Verificar si el producto ya fue subido
        if product_id and self.is_product_uploaded(product_id):
            print(f"  ⚠ Producto '{product_title}' (ID: {product_id}) ya fue subido anteriormente. Saltando...")
            return False

        print(f"→ Subiendo producto: {product_title}")

        try:
            # Obtener la primera variante (por ahora subimos solo la primera)
            variant = product.get('variants', [{}])[0]

            # 1. Subir imágenes PRIMERO (ignorando la primera)
            images = variant.get('images', [])
            if images:
                # Ignorar la primera imagen, procesar solo desde la segunda en adelante
                images_to_upload = images[1:] if len(images) > 1 else []

                if images_to_upload:
                    # Construir rutas completas
                    image_paths = []
                    for img in images_to_upload:
                        if 'src' in img:
                            # Remover el / inicial de /assets/fotos/...
                            relative_path = img['src'].lstrip('/')
                            # Combinar con la ruta base
                            full_path = os.path.join(images_base_path, relative_path)
                            image_paths.append(full_path)

                    print(f"  → Ignorando primera imagen, procesando {len(image_paths)} imagen(es)...")
                    self.upload_product_images(image_paths)
                else:
                    print("  ⚠ Solo hay 1 imagen (se ignora por defecto)")
            else:
                print("  ⚠ Este producto no tiene imágenes")

            time.sleep(1)

            # 2. Rellenar nombre (PRIMERO)
            time.sleep(0.5)
            self.fill_product_name(product.get('title', ''))

            # 3. Rellenar precio
            time.sleep(0.5)
            price = variant.get('price', variant.get('priceWithoutOff', 0))
            self.fill_product_price(price)

            # 4. Rellenar descripción
            time.sleep(0.5)
            description = product.get('description', '')
            if description:
                self.fill_product_description(description)

            # 5. Rellenar enlace (con el formato especificado)
            time.sleep(0.5)
            self.fill_product_link(product.get('title', ''))

            # 6. Rellenar código
            time.sleep(0.5)
            code = product.get('identificador', '')
            if code:
                self.fill_product_code(code)

            # 7. Seleccionar país de origen (ÚLTIMO Y MUY IMPORTANTE)
            time.sleep(1)
            print("  → Ahora seleccionando país de origen...")
            self.fill_country_of_origin("EC")  # EC = código de Ecuador

            # 8. Guardar producto (presionar botón "Añadir al catálogo")
            time.sleep(1)
            self.save_product()

            # 9. Guardar el ID del producto en el archivo
            if product_id:
                self._save_uploaded_id(product_id)

            print(f"✓ Producto '{product_title}' procesado correctamente")
            return True

        except Exception as e:
            print(f"✗ Error al subir producto: {e}")
            import traceback
            traceback.print_exc()
            return False

    def upload_all_products(self, json_path, images_base_path="./", limit=None):
        """
        Sube todos los productos del JSON.

        Args:
            json_path: Ruta al archivo JSON
            images_base_path: Ruta base de las imágenes
            limit: Número máximo de productos a subir (None = todos)

        Returns:
            tuple: (exitosos, fallidos, saltados)
        """
        products = self.load_products_from_json(json_path)

        if not products:
            return 0, 0, 0

        if limit:
            products = products[:limit]

        successful = 0
        failed = 0
        skipped = 0

        for i, product in enumerate(products, 1):
            print(f"\n{'='*60}")
            print(f"Producto {i}/{len(products)}")
            print(f"{'='*60}")

            # Subir el producto
            result = self.upload_product(product, images_base_path)

            if result is True:
                successful += 1

                # Si se subió exitosamente y NO es el último producto, abrir formulario para el siguiente
                if i < len(products):
                    print("\n  → Preparando formulario para el siguiente producto...")
                    time.sleep(3)

                    try:
                        add_button = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Añadir un artículo nuevo']"))
                        )
                        add_button.click()
                        time.sleep(3)
                        print("  ✓ Formulario listo para siguiente producto")
                    except Exception as e:
                        print(f"  ⚠ Error al abrir formulario: {e}")

            elif result is False and product.get('identificador') and self.is_product_uploaded(product.get('identificador')):
                skipped += 1
            else:
                failed += 1

            # Pausa entre productos
            time.sleep(1)

        print(f"\n{'='*60}")
        print(f"Resumen: {successful} exitosos, {failed} fallidos, {skipped} saltados (ya subidos)")
        print(f"{'='*60}")

        return successful, failed, skipped
