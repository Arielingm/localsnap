#!/bin/bash

#--------------------------------------------
# Variables para ubicar directorios durante la ejecucion del sistema.
export BASE_DIR=$(cd $(dirname $BASH_SOURCE) && pwd)/..
export DATE=$(date +'%Y%m%d')
export DATA_DIR=$BASE_DIR/data
export SCRIPTS_DIR=$BASE_DIR/scripts
export DOWNLOAD_DIR=$BASE_DIR/download
export PYTHONPATH=$SCRIPTS_DIR:$PYTHONPATH:$BASE_DIR
export SESSION_DIR=$BASE_DIR/data/$DATE
export INFO_DIR=$BASE_DIR/info
export STORE_USER="datascience"
export STORE_PWS="Tia_2024"
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$DOWNLOAD_DIR/Cbuild/lib:$DOWNLOAD_DIR/Cbuild/lib/HCNetSDKCom
#--------------------------------------------

# Activar entorno virtual
if [ -f "$BASE_DIR/ambiente/bin/activate" ]; then
    source $BASE_DIR/ambiente/bin/activate
else
    echo "Entorno virtual no encontrado en $BASE_DIR/ambiente/"
    exit 1
fi

# Ejecutar Uvicorn para levantar la app FastAPI
uvicorn scripts.old_main:app --host 0.0.0.0 --port 8000 --reload

# Desactivar entorno (opcional, ya que se cerrará al terminar uvicorn)
deactivate
