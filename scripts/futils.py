#from scripts.data_manager import *
from scripts.old_data_manager import *
from download.hiktool import SDK_download_images_from_camera_list

DATE            = dt.now().strftime("%Y%m%d")
DATA_DIR        = os.environ.get("DATA_DIR", "/tmp/data")
SESSION_DIR     = os.path.join(DATA_DIR, DATE) 
DOWNLOAD_DIR    = os.environ.get("DOWNLOAD_DIR", "/var/task/download")
STORE_USER      = os.environ.get("STORE_USER")
STORE_PWS       = os.environ.get("STORE_PWS")
LOGS_FILEPATH   = os.path.join(DATA_DIR,"main_logs.txt")

BUCKET_NAME     = os.environ.get("BUCKET_NAME")
BUCKET_PREFIX   = os.environ.get("BUCKET_PREFIX")

EXPIRA_URL      = 600

def download_full_net_devices(cameras_ip,output_dir):
    """
   
    """
    arreglo = []
    for ip in cameras_ip.keys():
        channels = cameras_ip[ip]
        arreglo.append({
                        "ip"        : ip,
                        "user"      : STORE_USER,
                        "pasw"      : STORE_PWS,
                        "channels"  : [[ch,[],[]] for ch in channels]
                        })
    SDK_download_images_from_camera_list(arreglo, imagedir=output_dir, downloadir=DOWNLOAD_DIR)

def setup_logger(name, log_file=None, debug=False):
    os.makedirs(os.path.dirname(log_file), exist_ok=True) if log_file else None

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG if debug else logging.INFO)
    logger.propagate = False  # Evita duplicados si se llama más de una vez

    formatter = logging.Formatter('[%(asctime)s] [%(filename)-12s:%(lineno)-4d] : %(message)s')

    if not logger.handlers:
        if log_file:
            file_handler = logging.FileHandler(log_file, mode='a')
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        # Siempre agregar un StreamHandler para consola/CloudWatch
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    return logger
