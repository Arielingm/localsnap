from fastapi import FastAPI, HTTPException
from scripts.futils import *
from concurrent.futures import ThreadPoolExecutor, as_completed
from mangum import Mangum

app = FastAPI()

# Inicializa logger y AWS manager
LOGGER = setup_logger(name="main", log_file=LOGS_FILEPATH)

aws_manager = awsManager(
    BUCKET_NAME,
    LOGGER
)

@app.get("/locales")
def get_locales():
    """Devuelve la lista de locales disponibles"""
    try:
        lista_locales = aws_manager.folders(BUCKET_PREFIX)
        return {"locales": sorted(lista_locales)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/{store_number}")
def download_images(store_number: str):
    """Descarga imágenes de las cámaras del local y devuelve lista de rutas"""
    try:
        LOGGER.info(f"Iniciando descarga de imágenes para tienda: {store_number}")
        config_path = os.path.join(BUCKET_PREFIX, f'{store_number}/{store_number}.json')
        LOGGER.info(f"Buscando configuración en: {config_path}")

        CAMERAS_INFO = aws_manager.get_json_from_aws(config_path)["heatmap"]["cameras"]
        if not CAMERAS_INFO:
            LOGGER.warning("No se encontraron cámaras para este local.")
            raise HTTPException(status_code=404, detail="No se encontraron cámaras para este local.")

        CAMERAS_IP = {
            ip: [cam['channel'] for cam in ipdata["data"]]
            for ip, ipdata in CAMERAS_INFO.items()
        }
        LOGGER.info(f"Cámaras detectadas: {CAMERAS_IP}")
        # Directorio dedicado por tienda
        store_dir = os.path.join(SESSION_DIR, store_number)
        os.makedirs(store_dir, exist_ok=True)
        LOGGER.info(f"Descargando imágenes en: {store_dir}")
        download_full_net_devices(CAMERAS_IP, output_dir=store_dir)

        s3_prefix = f"localsnap_imagen/{store_number}/"
        resultados = {}
        def upload_image(ip, ch):
            img_name = f"{ip}_{ch}.jpg"
            img_path = os.path.join(store_dir, img_name)
            s3_path = f"{s3_prefix}{img_name}"
            if os.path.exists(img_path):
                LOGGER.info(f"Subiendo {img_path} a {s3_path}")
                aws_manager.put_file_to_aws(img_path, s3_path)
                url= aws_manager.generate_presigned_url(s3_path, expiration=EXPIRA_URL)
                return ip, {"canal": ch, "url_acceso": url}
            else:
                LOGGER.warning(f"Imagen no encontrada: {img_path}")
                return None

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = []
            for ip, channels in CAMERAS_IP.items():
                for ch in channels:
                    futures.append(executor.submit(upload_image, ip, ch))

            for future in as_completed(futures):
                result = future.result()
                if result:
                    ip, data = result
                    if ip not in resultados:
                        resultados[ip] = []
                    resultados[ip].append(data)
        LOGGER.info(f"Imágenes subidas con URLs firmadas agrupadas: {resultados}")
        return {"imagenes_subidas": resultados}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
handler = Mangum(app)