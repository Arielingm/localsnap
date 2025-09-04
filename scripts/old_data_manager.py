import json
import boto3
import os
import logging
import warnings
from datetime import datetime as dt
warnings.filterwarnings('ignore')

class awsManager():
    def __init__(self,AWS_ACCESS_KEY_ID,AWS_SECRET_ACCESS_KEY,BUCKET_NAME,LOGGING):
        self.AWS_ACCESS_KEY_ID      = AWS_ACCESS_KEY_ID     
        self.AWS_SECRET_ACCESS_KEY  = AWS_SECRET_ACCESS_KEY 
        self.BUCKET_NAME            = BUCKET_NAME           
        self.logging                = LOGGING

    def get_json_from_aws(self,remote_bucket_path):
        json_data = None
        try:
            # connect to aws
            s3 = boto3.client('s3', aws_access_key_id=self.AWS_ACCESS_KEY_ID, aws_secret_access_key=self.AWS_SECRET_ACCESS_KEY)
            #s3 = boto3.client('s3')
            # get object
            response = s3.get_object(Bucket=self.BUCKET_NAME, Key=remote_bucket_path)
            
            # load response as json
            json_data= json.loads(response['Body'].read().decode('utf-8'))
            
            self.logging.info(f"AWS GET: status: ok | {remote_bucket_path}")
        except Exception as e:
            self.logging.info(f"AWS GET: status: ERROR | {remote_bucket_path} | Traceback: {e} ")
        return json_data
    
    def folders(self,prefix):
        try:
            s3 = boto3.client('s3', aws_access_key_id=self.AWS_ACCESS_KEY_ID, aws_secret_access_key=self.AWS_SECRET_ACCESS_KEY)
            #s3 = boto3.client('s3')
            response = s3.list_objects_v2(Bucket=self.BUCKET_NAME, Prefix=prefix, Delimiter='/')
            folders = [prefix['Prefix'].split("/")[-2] for prefix in response.get('CommonPrefixes', [])]
            self.logging.info(f"AWS GET FOLDERS: status: ok | {prefix}")
        except Exception as e:
            self.logging.info(f"AWS GET FOLDERS: status: ERROR | {prefix} | Traceback: {e} ")
        return folders
    
    def put_file_to_aws(self,local_filepath,remote_bucket_path):
        try:
            # connect to aws
            s3 = boto3.client('s3', aws_access_key_id=self.AWS_ACCESS_KEY_ID, aws_secret_access_key=self.AWS_SECRET_ACCESS_KEY)
            #s3 = boto3.client('s3')
            # upload file
            s3.upload_file(local_filepath, self.BUCKET_NAME, remote_bucket_path)

            self.logging.info(f'AWS PUT: status ok | {remote_bucket_path}')
        except Exception as e:
            self.logging.info(f'AWS PUT: status ERROR | {remote_bucket_path} | traceback : {e}')            

    def put_fileobj_to_aws(self, fileobj, remote_bucket_path):
        """
        Sube un objeto file-like (por ejemplo BytesIO) a S3.
        fileobj: objeto que tiene método read(), como BytesIO.
        remote_bucket_path: ruta/key en el bucket S3.
        """
        try:
            s3 = boto3.client('s3', aws_access_key_id=self.AWS_ACCESS_KEY_ID,
                                   aws_secret_access_key=self.AWS_SECRET_ACCESS_KEY)
            #s3 = boto3.client('s3')
            s3.upload_fileobj(fileobj, self.BUCKET_NAME, remote_bucket_path)
            self.logging.info(f'AWS PUT OBJ: status ok | {remote_bucket_path}')
        except Exception as e:
            self.logging.info(f'AWS PUT OBJ: status ERROR | {remote_bucket_path} | traceback: {e}')
