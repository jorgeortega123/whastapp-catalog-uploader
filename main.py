from whatsapp_driver import WhatsAppDriver
from product_uploader import ProductUploader
import time


def main():
    """
    Ejemplo de uso del WhatsAppDriver.
    Al ejecutar este script, se abrirá WhatsApp Web.
    Si es la primera vez, deberás escanear el código QR.
    En ejecuciones posteriores, la sesión ya estará iniciada.
    """

    print("=" * 60)
    print("WhatsApp Web Driver - Iniciando...")
    print("=" * 60)
    print()

    # Crear instancia del driver
    # La sesión se guardará en ./chrome_profile/
    wa_driver = WhatsAppDriver(user_data_dir="./chrome_profile")

    try:
        # Iniciar el navegador
        if not wa_driver.start():
            print("No se pudo iniciar el navegador. Verifica la instalación de Chrome y ChromeDriver.")
            return

        # Cargar WhatsApp Web
        if not wa_driver.load_whatsapp(timeout=60):
            print("No se pudo cargar WhatsApp Web.")
            wa_driver.close()
            return

        print("\n" + "=" * 60)
        print("WhatsApp Web está completamente listo para usar")
        print("=" * 60)
        print()

        # Hacer clic en el botón de Herramientas automáticamente
        print("→ Intentando presionar el botón de Herramientas...")
        if not wa_driver.click_tools_button():
            print("⚠ No se pudo hacer clic en el botón de Herramientas")
            print("  Puedes continuar manualmente")
            return

        # Si funcionó, ahora presionar el botón de Catálogo
        if not wa_driver.click_catalog_button():
            print("⚠ No se pudo hacer clic en el botón de Catálogo")
            print("  Puedes continuar manualmente")
            return

        # Si funcionó, presionar el botón de Añadir artículo
        if not wa_driver.click_add_item_button():
            print("⚠ No se pudo hacer clic en 'Añadir un artículo nuevo'")
            print("  Puedes continuar manualmente")
            return

        print("\n" + "=" * 60)
        print("Formulario de producto abierto")
        print("=" * 60)

        # Crear uploader de productos
        uploader = ProductUploader(wa_driver.get_driver())

        # Subir productos desde el JSON
        json_path = "productos.json"
        images_base_path = "C:/Users/Jorge/Documents/jandrea/public/"

        print("\n→ Iniciando carga de TODOS los productos...")
        print("  (Los productos ya subidos serán saltados automáticamente)")

        uploader.upload_all_products(
            json_path=json_path,
            images_base_path=images_base_path,
            limit=None  # Subir TODOS los productos
        )

        print()
        print("El navegador permanecerá abierto.")
        print("Presiona Ctrl+C para cerrar el navegador y terminar el programa.")
        print()

        # Mantener el navegador abierto
        # Aquí puedes agregar tu lógica personalizada
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n→ Interrupción detectada. Cerrando...")
    except Exception as e:
        print(f"\n✗ Error inesperado: {e}")
    finally:
        wa_driver.close()
        print("\nPrograma finalizado.")


if __name__ == "__main__":
    main()
