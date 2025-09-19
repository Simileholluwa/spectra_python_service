from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from qdrant_client import QdrantClient
import os
from typing import List
import shutil
import uuid
from app.utils.embedding_utils import generate_embedding
from app.utils.media_utils import image_metadata, video_metadata
from app.utils.tag_generator import generate_image_tags, generate_video_tags
from app.utils.verify_upload import verify_token

router = APIRouter()
UPLOAD_FOLDER = "temp_search_files"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Qdrant client
qdrant = QdrantClient(
    host=os.getenv("QDRANT_HOST", "localhost"), 
    port=int(os.getenv("QDRANT_PORT", 6333)))
COLLECTION_NAME = "spectra_content"

SIMILARITY_THRESHOLD = 0.94

@router.post("/search_vector")
async def search_vector(user_id: str = Depends(verify_token), 
                        files: List[UploadFile] = File(...), 
                        content_type: str = "image"
                        ):
    
    if "image" not in content_type and "video" not in content_type:
        raise HTTPException(status_code=400, 
                            detail="Content type must be 'image' or 'video'"
                            )

    results = []
    temp_files_to_remove = []

    try:
        for file in files:
            # Save temporary file
            file_extension = file.filename.split('.')[-1]
            temp_filename = f"{uuid.uuid4()}.{file_extension}"
            file_path = os.path.join(UPLOAD_FOLDER, temp_filename)
            temp_files_to_remove.append(file_path)

            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            # Generate embedding
            vector = generate_embedding(file_path, content_type)

            # Search in Qdrant
            search_result = qdrant.search(
                collection_name=COLLECTION_NAME,
                query_vector=vector.tolist(),
                limit=3  # You can increase this if needed
            )

            if search_result and search_result[0].score > SIMILARITY_THRESHOLD:
                result = {
                    "fileName": file.filename,
                    "isDuplicate": True,
                    "similarity": search_result[0].score,
                    "tags": [],
                    "thumbnail": "",
                    "resolution": "",
                    "videoDuration": ""
                }
            else:
                if "image" in content_type:
                    tags = generate_image_tags(file_path)
                    metadata = image_metadata(file_path)
                else:
                    tags = generate_video_tags(file_path)
                    metadata = video_metadata(file_path)
                result = {
                    "fileName": file.filename,
                    "isDuplicate": False,
                    "similarity": search_result[0].score if search_result else 0.0,
                    "tags": tags,
                    "thumbnail": metadata.get("thumbnail", ""),
                    "resolution": metadata.get("resolution", ""),
                    "videoDuration": metadata.get("videoDuration", "")
                }
            results.append(result)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        for file_path in temp_files_to_remove:
            if os.path.exists(file_path):
                os.remove(file_path)
