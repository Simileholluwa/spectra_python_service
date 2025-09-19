from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import boto3
from typing import List
import os

router = APIRouter()
load_dotenv()
AWS_REGION = os.getenv("AWS_REGION")
AWS_BUCKET = os.getenv("AWS_BUCKET_NAME")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_KEY")
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY")
AWS_CLOUDFRONT_URL = os.getenv("AWS_CLOUDFRONT_URL")

s3 = boto3.client("s3", region_name=AWS_REGION, 
aws_access_key_id=AWS_ACCESS_KEY, 
aws_secret_access_key=AWS_SECRET_KEY)

class FileData(BaseModel):
    fileName: str
    contentType: str
    filePath: str

class PresignedUrlRequest(BaseModel):
    files: List[FileData]

@router.post("/presigned_url")
async def create_presigned_url(request: PresignedUrlRequest):
    try:
        response_data = []
        for file_data in request.files:
            url = s3.generate_presigned_url(
                "put_object",
                Params={
                    "Bucket": AWS_BUCKET,
                    "Key": file_data.fileName,
                    "ContentType": file_data.contentType
                },
                ExpiresIn=900,
            )
            file_url = f"https://{AWS_CLOUDFRONT_URL}/{file_data.fileName}"
            response_data.append({
                "uploadUrl": url, 
                "fileUrl": file_url,
                "filePath": file_data.filePath
            })
        return response_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
