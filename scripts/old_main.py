from fastapi import FastAPI, HTTPException
from scripts.futils import *
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
app = FastAPI()

# Inicializa logger y AWS manager
LOGGER = setup_logger(name="main", log_file=LOGS_FILEPATH)

BUCKET_NAME     = "ds-bucket-name-prod"
BUCKET_PREFIX   = "bucket_prefix/info/jsons/"
STORE_USER      = "store_user"
STORE_PWS       = "store_pws"
AWS_ACCESS_KEY_ID  ="AKI"
AWS_SECRET_ACCESS_KEY = "dy55zm"


aws_manager = awsManager(
    AWS_ACCESS_KEY_ID,
    AWS_SECRET_ACCESS_KEY,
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
    start_time = time.time()
    try:
        t1 = time.time()
        config_path = os.path.join(BUCKET_PREFIX, f'{store_number}/{store_number}.json')
        CAMERAS_INFO = aws_manager.get_json_from_aws(config_path)["heatmap"]["cameras"]
        t2 = time.time()
        LOGGER.info(f"⏱️ Tiempo JSON AWS para {store_number}: {t2 - t1:.2f} s")
        if not CAMERAS_INFO:
            raise HTTPException(status_code=404, detail="No se encontraron cámaras para este local.")

        CAMERAS_IP = {
            ip: [cam['channel'] for cam in ipdata["data"]]
            for ip, ipdata in CAMERAS_INFO.items()
        }

        # Directorio dedicado por tienda
        store_dir = os.path.join(SESSION_DIR, store_number)
        os.makedirs(store_dir, exist_ok=True)
        t3 = time.time()
        download_full_net_devices(CAMERAS_IP, output_dir=store_dir)
        t4 = time.time()
        LOGGER.info(f"⏱️ Tiempo captura imágenes {store_number}: {t4 - t3:.2f} s")
        t5 = time.time()
        s3_prefix = f"localsnap_imagen/{store_number}/"
        uploaded = []
        def upload_image(img_path, s3_path):
            if os.path.exists(img_path):
                aws_manager.put_file_to_aws(img_path, s3_path)
                return s3_path
            else:
                LOGGER.warning(f"Imagen no encontrada: {img_path}")
                return None

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = []
            for ip, channels in CAMERAS_IP.items():
                for ch in channels:
                    img_name = f"{ip}_{ch}.jpg"
                    img_path = os.path.join(store_dir, img_name)
                    s3_path = f"{s3_prefix}{img_name}"
                    futures.append(executor.submit(upload_image, img_path, s3_path))

            for future in as_completed(futures):
                result = future.result()
                if result:
                    uploaded.append(result)
        t6 = time.time()
        LOGGER.info(f"⏱️ Tiempo subida a S3 {store_number}: {t6 - t5:.2f} s")

        total_time = time.time() - start_time
        LOGGER.info(f"⏱️ Tiempo total {store_number}: {total_time:.2f} segundos")
        return {"imagenes_subidas": uploaded}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
