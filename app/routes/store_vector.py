from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance
from typing import List
import uuid
import os
import shutil
from app.utils.embedding_utils import generate_embedding
from app.utils.verify_upload import verify_token

router = APIRouter()
UPLOAD_FOLDER = "uploaded_files"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Qdrant client setup
qdrant = QdrantClient(host=os.getenv("QDRANT_HOST", "localhost"), 
                      port=int(os.getenv("QDRANT_PORT", 6333)))
COLLECTION_NAME = "spectra_content"

# Create collection if it doesn't exist
if not qdrant.collection_exists(COLLECTION_NAME):
    qdrant.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=512, 
                                    distance=Distance.COSINE
                                    ),
    )

@router.post("/store_vector")
async def store_vector(files: List[UploadFile] = File(...), 
                       content_type: str = "image", 
                       user_id: str = Depends(verify_token)
                       ):
    if "image" not in content_type and "video" not in content_type:
        raise HTTPException(status_code=400, detail="Content type must be 'image' or 'video'")

    points_to_upsert = []
    temp_files_to_remove = []

    try:
        for file in files:
            # Save uploaded file temporarily
            file_extension = file.filename.split('.')[-1]
            unique_filename = f"{uuid.uuid4()}.{file_extension}"
            file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
            temp_files_to_remove.append(file_path)

            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            # Generate vector embedding
            vector = generate_embedding(file_path, content_type)

            # Prepare point for Qdrant
            point_id = str(uuid.uuid4())
            points_to_upsert.append(
                PointStruct(id=point_id, vector=vector.tolist(), payload={
                    "filename": file.filename,
                    "content_type": content_type,
                })
            )

        if points_to_upsert:
            qdrant.upsert(
                collection_name=COLLECTION_NAME,
                points=points_to_upsert
            )
        return {"success": True, "user_id": user_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        for file_path in temp_files_to_remove:
            if os.path.exists(file_path):
                os.remove(file_path)
