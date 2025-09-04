import json
import boto3
from boto3.s3.transfer import S3Transfer, TransferConfig
import os
import logging
import warnings
from datetime import datetime as dt
warnings.filterwarnings('ignore')

class awsManager():
    def __init__(self,BUCKET_NAME,LOGGING):
        self.BUCKET_NAME            = BUCKET_NAME           
        self.logging                = LOGGING

                # Instancia persistente de sesión y cliente
        self.s3_client = boto3.client('s3')

        # Transfer Manager para subidas optimizadas
        self.transfer = S3Transfer(
            self.s3_client,
            config=TransferConfig(
                multipart_threshold=8 * 1024 * 1024,   # 8 MB
                max_concurrency=10,
                multipart_chunksize=8 * 1024 * 1024,
                use_threads=True
            )
        )


    def get_json_from_aws(self, remote_bucket_path):
        json_data = None
        try:
            response = self.s3_client.get_object(Bucket=self.BUCKET_NAME, Key=remote_bucket_path)
            json_data = json.loads(response['Body'].read().decode('utf-8'))
            self.logging.info(f"AWS GET: status: ok | {remote_bucket_path}")
        except Exception as e:
            self.logging.info(f"AWS GET: status: ERROR | {remote_bucket_path} | Traceback: {e}")
        return json_data

    

    def folders(self, prefix):
        try:
            response = self.s3_client.list_objects_v2(Bucket=self.BUCKET_NAME, Prefix=prefix, Delimiter='/')
            folders = [prefix['Prefix'].split("/")[-2] for prefix in response.get('CommonPrefixes', [])]
            self.logging.info(f"AWS GET FOLDERS: status: ok | {prefix}")
        except Exception as e:
            self.logging.info(f"AWS GET FOLDERS: status: ERROR | {prefix} | Traceback: {e}")
            folders = []
        return folders
    
    def put_file_to_aws(self, local_filepath, remote_bucket_path):
        try:
            self.transfer.upload_file(local_filepath, self.BUCKET_NAME, remote_bucket_path)
            self.logging.info(f"AWS PUT: status ok | {remote_bucket_path}")
        except Exception as e:
            self.logging.info(f"AWS PUT: status ERROR | {remote_bucket_path} | Traceback: {e}")
            
                  
    def generate_presigned_url(self, object_key, expiration=600):
        """
        Genera una URL firmada para acceder temporalmente a un objeto en S3.
        
        object_key: ruta del objeto en el bucket (Key)
        expiration: tiempo en segundos que la URL será válida
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.BUCKET_NAME, 'Key': object_key},
                ExpiresIn=expiration
            )
            self.logging.info(f"AWS URL FIRMADA: status ok | {object_key}")
            return url
        except Exception as e:
            self.logging.info(f"AWS URL FIRMADA: status ERROR | {object_key} | Traceback: {e}")
            return None