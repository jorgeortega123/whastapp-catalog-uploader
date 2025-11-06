# WhatsApp Business Catalog Uploader

Automatización para subir productos masivamente al catálogo de WhatsApp Business.

**Propietario:** Jorge Ortega

---

## Descripción

Este proyecto automatiza la carga masiva de productos al catálogo de WhatsApp Business utilizando Selenium WebDriver. Permite mantener una sesión persistente de WhatsApp Web y subir productos desde un archivo JSON con toda su información: nombre, precio, descripción, imágenes, enlaces y país de origen.

### Características principales

- Persistencia de sesión de WhatsApp Web (no requiere escanear QR en cada ejecución)
- Carga automática de productos desde archivo JSON
- Control de productos ya subidos para evitar duplicados
- Subida de múltiples imágenes por producto
- Configuración automática del país de origen (Ecuador)
- Generación automática de enlaces a productos
- Logs detallados del proceso de carga

---

## Instalación

### Requisitos previos

- Python 3.7 o superior
- Google Chrome instalado
- ChromeDriver compatible con tu versión de Chrome

### Pasos de instalación

1. **Clonar o descargar el proyecto**

```bash
cd upload-catalog-wa-bussiness-jandrea
```

2. **Instalar dependencias**

```bash
pip install selenium
```

3. **Instalar ChromeDriver**

   - Descarga ChromeDriver desde: https://chromedriver.chromium.org/
   - Asegúrate de que la versión coincida con tu versión de Chrome
   - Agrega ChromeDriver al PATH del sistema o colócalo en la carpeta del proyecto

4. **Configurar la ruta de las imágenes**

   En [main.py](main.py), edita la variable `images_base_path` con la ruta donde están tus imágenes:

```python
images_base_path = "C:/ruta/a/tus/imagenes/"
```

---

## Uso

### Primera ejecución

1. **Ejecutar el script**

```bash
python main.py
```

2. **Escanear código QR**

   En la primera ejecución, se abrirá WhatsApp Web y deberás escanear el código QR desde tu teléfono. La sesión quedará guardada en la carpeta `chrome_profile/`.

3. **El script automáticamente:**
   - Navegará a Herramientas → Catálogo
   - Abrirá el formulario de "Añadir artículo nuevo"
   - Comenzará a subir los productos del archivo `productos.json`

### Ejecuciones posteriores

En ejecuciones futuras, el navegador ya tendrá la sesión iniciada y comenzará directamente a subir productos.

### Controlar la cantidad de productos

Para subir un número limitado de productos, edita en [main.py:76](main.py#L76):

```python
uploader.upload_all_products(
    json_path=json_path,
    images_base_path=images_base_path,
    limit=10  # Cambia None por el número deseado
)
```

### Detener la ejecución

Presiona `Ctrl+C` para detener el programa. Los productos ya subidos quedarán registrados en `uploaded_products.txt`.

---

## Estructura de archivos

```
upload-catalog-wa-bussiness-jandrea/
│
├── main.py                    # Script principal
├── whatsapp_driver.py         # Driver de Selenium para WhatsApp
├── product_uploader.py        # Lógica de carga de productos
├── productos.json             # Archivo con los productos a subir
├── uploaded_products.txt      # IDs de productos ya subidos
│
├── chrome_profile/            # Sesión de Chrome guardada
│
└── README.md                  # Este archivo
```

---

## Estructura del archivo productos.json

El archivo `productos.json` debe ser un **array de objetos** con la siguiente estructura:

### Campos principales

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `title` | string | Sí | Nombre del producto |
| `identificador` | string | Sí | ID único del producto (para control de duplicados) |
| `description` | string | No | Descripción detallada del producto |
| `categoryId` | string | No | ID de categoría (informativo) |
| `topicTag` | array | No | Etiquetas del producto |
| `variants` | array | Sí | Array de variantes del producto |

### Estructura de `variants`

Cada producto debe tener al menos una variante con los siguientes campos:

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `price` | number | Sí | Precio del producto |
| `priceWithoutOff` | number | No | Precio sin descuento (alternativo) |
| `images` | array | Sí | Array de imágenes del producto |
| `colors` | array | No | Array de colores del producto |
| `sizes` | object | No | Dimensiones (x, y, z) |

### Estructura de `images`

Cada variante debe contener un array de imágenes:

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `src` | string | Sí | Ruta relativa de la imagen (ej: `/assets/fotos/producto/main.png`) |
| `text` | string | No | Texto descriptivo de la imagen |

**IMPORTANTE:** El sistema **ignora la primera imagen** del array y solo sube desde la segunda en adelante.

### Ejemplo completo

```json
[
  {
    "title": "Caja decorativa",
    "categoryId": "5a",
    "identificador": "cgrc1",
    "description": "Caja grande, con detalles en los laterales que permite ver en parte lo que contiene. La tapa está pintada internamente con un color rojo vivo.",
    "topicTag": [
      "cajita",
      "cajas",
      "a02"
    ],
    "variants": [
      {
        "images": [
          {
            "src": "/assets/fotos/caja-grande/main.png"
          },
          {
            "src": "/assets/fotos/caja-grande/1st.png",
            "text": ""
          },
          {
            "src": "/assets/fotos/caja-grande/2st.png",
            "text": ""
          }
        ],
        "colors": [
          {
            "color": "#d6ac6b",
            "name": "Estructura"
          },
          {
            "color": "red",
            "name": "Interior de la tapa"
          }
        ],
        "priceWithoutOff": 9.5,
        "price": 5.25,
        "sizes": {
          "x": 12.1,
          "y": 27.8,
          "z": 15
        }
      }
    ]
  },
  {
    "title": "Otro producto",
    "identificador": "prod002",
    "description": "Descripción del segundo producto",
    "variants": [
      {
        "price": 10.50,
        "images": [
          {
            "src": "/assets/fotos/producto2/main.png"
          },
          {
            "src": "/assets/fotos/producto2/1st.png"
          }
        ]
      }
    ]
  }
]
```

### Notas importantes sobre las rutas de imágenes

1. Las rutas en `src` son **relativas** (ej: `/assets/fotos/...`)
2. El sistema concatena `images_base_path` + `src` para formar la ruta completa
3. Ejemplo:
   - `images_base_path` = `"C:/Users/Jorge/Documents/jandrea/public/"`
   - `src` = `"/assets/fotos/caja-grande/main.png"`
   - Ruta final = `"C:/Users/Jorge/Documents/jandrea/public/assets/fotos/caja-grande/main.png"`

---

## Comportamiento del sistema

### Control de duplicados

El sistema registra cada producto subido en `uploaded_products.txt` usando el campo `identificador`. Si un producto ya está en este archivo, será saltado automáticamente.

### Proceso de carga por producto

Para cada producto, el sistema:

1. Verifica si ya fue subido previamente
2. Sube las imágenes (ignora la primera)
3. Rellena el nombre del producto
4. Rellena el precio
5. Rellena la descripción
6. Genera y rellena el enlace: `https://www.jandrea.art/buscar?query={title}`
7. Rellena el código del artículo (identificador)
8. Selecciona el país de origen: **Ecuador (EC)**
9. Presiona "Añadir al catálogo"
10. Espera confirmación y abre nuevo formulario

### Logs

El sistema imprime logs detallados en consola:

```
→ Subiendo producto: Caja decorativa
  → Ignorando primera imagen, procesando 2 imagen(es)...
    ✓ Encontrada: 1st.png
    ✓ Encontrada: 2st.png
  ✓ Nombre: Caja decorativa
  ✓ Precio: $5.25
  ✓ Descripción: Caja grande, con detalles en los laterales...
  ✓ Enlace: https://www.jandrea.art/buscar?query=Caja decorativa
  ✓ Código: cgrc1
  ✓ País de origen: Ecuador seleccionado y guardado
  ✓✓✓ PRODUCTO GUARDADO EN EL CATÁLOGO ✓✓✓
```

---

## Solución de problemas

### El navegador no abre
- Verifica que Chrome esté instalado
- Asegúrate de que ChromeDriver esté en el PATH o en la carpeta del proyecto
- Verifica que la versión de ChromeDriver coincida con tu versión de Chrome

### "No se encontraron imágenes válidas"
- Verifica que la ruta `images_base_path` sea correcta
- Asegúrate de que las imágenes existan en las rutas especificadas en el JSON
- Verifica que las rutas usen el formato correcto (ej: `/assets/fotos/...`)

### El producto se sube sin imágenes
- Recuerda que el sistema **ignora la primera imagen** del array
- Asegúrate de tener al menos 2 imágenes en el array `images`

### "Producto ya subido anteriormente"
- El sistema evita duplicados usando el campo `identificador`
- Si necesitas volver a subir un producto, elimina su ID de `uploaded_products.txt`

---

## Licencia

Proyecto desarrollado por Jorge Ortega.

---

## Contacto

Para consultas o soporte, contactar al propietario: **Jorge Ortega**
