# Etapa 1: build del binario
FROM python:3.12-slim as builder

RUN apt-get update && apt-get install -y g++ build-essential libstdc++6
WORKDIR /build

COPY download/Cbuild /build/download/Cbuild
RUN g++ -std=c++11 -o /build/Download_jpg /build/download/Cbuild/Download_jpg.cpp \
    -lhcnetsdk -lHCCore -lhpr -lHCCoreDevCfg \
    -L /build/download/Cbuild/lib -L /build/download/Cbuild/lib/HCNetSDKCom

# Etapa 2: imagen para Lambda
FROM public.ecr.aws/lambda/python:3.12

WORKDIR /var/task

COPY --from=builder /build/Download_jpg ./download/Cbuild/Download_jpg
COPY download/Cbuild/lib /var/task/download/Cbuild/lib
COPY download/Cbuild/lib/HCNetSDKCom /var/task/download/Cbuild/lib/HCNetSDKCom
COPY . .

ENV LD_LIBRARY_PATH=/usr/local/lib:/usr/lib:/var/task/download/Cbuild/lib:/var/task/download/Cbuild/lib/HCNetSDKCom

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

CMD ["scripts.main.handler"]
