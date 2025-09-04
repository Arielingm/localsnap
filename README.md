# LocalSnap

**LocalSnap** es una herramienta diseñada para capturar cámaras locales de manera eficiente. Esta aplicación permite realizar capturas de cámaras automáticamente y almacenarlas en un directorio especificado, lo que facilita la documentación o el monitoreo visual de los locales.

## Requisitos

- Python 3.12

Instalar las requisitos con pip:

```bash
pip install -r requirements.txt
```
# Estructura del Proyecto

El proyecto incluye dos variantes principales:

- **`main / data_manager`**  
  Pensados para ejecutarse en un entorno de **Docker** y desplegarse en **AWS Lambda**.  
  Esta es la versión recomendada para entornos en la nube.

- **`old_main / old_data_manager`**  
  Diseñados para correrse en un **servidor local** utilizando **Uvicorn** y extrayendo información desde **JSON en AWS**.  
  Útiles para pruebas o despliegues locales.
  Ejecutar 
```bash
bash shells/main.sh 
```
---

## 🔧 Configuración

Para alternar entre una u otra versión, es necesario modificar las importaciones en `futils.py`:

```python
# Versión moderna (Docker + Lambda):
from scripts.data_manager import *

# Versión antigua (Servidor local con Uvicorn):
from scripts.old_data_manager import *
