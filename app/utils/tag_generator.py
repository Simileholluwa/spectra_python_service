from fastapi import HTTPException
import cv2
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
client = genai.Client()

def generate_image_tags(file_path: str) -> list[str]:
    try:
        my_file = client.files.upload(file=file_path)
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=[
                "Generate 5 to 7 relevant tags for this image. Return the tags as a comma-separated list.",
                my_file,
            ],
        )

        raw_output = response.text.strip()

        # Try to split the result into a clean list
        # Accepts comma-separated, bullet points, or plain list
        if "\n" in raw_output:
            tags = [line.strip("-• \t") for line in raw_output.split("\n") if line.strip()]
        else:
            tags = [tag.strip().lower() for tag in raw_output.split(",")]

        # Keep only alphanumeric tags (and hyphens)
        tags = [tag for tag in tags if tag.isalnum() or '-' in tag]

        return tags
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def extract_scene_frames(video_path, output_dir, threshold=30.0) -> list[str]:
    try:
        os.makedirs(output_dir, exist_ok=True)
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise Exception("Error opening video file")
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if frame_count == 0:
            raise Exception("Video has no frames")

        positions = [0, frame_count // 2 , frame_count - 1]

        saved = 0
        for i, pos in enumerate(positions):

            cap.set(cv2.CAP_PROP_POS_FRAMES, pos)
            ret, frame = cap.read()
            if ret:
                frame_path = os.path.join(output_dir, f"scene_{i}.jpg")
                cv2.imwrite(frame_path, frame)
                saved += 1

        cap.release()
        return [os.path.join(output_dir, f) for f in os.listdir(output_dir) if f.endswith(".jpg")]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def generate_video_tags(file_path: str) -> list[str]:
    try:
        frame_paths = extract_scene_frames(file_path, "temp_frames/")
        all_tags = set()

        for path in frame_paths:
            gemini_file = client.files.upload(file=path)
            response = client.models.generate_content(
                model="gemini-2.5-flash-lite",
                contents=[
                    "Generate 4 to 5 relevant tags for this image. Return tags as a comma-separated list.",
                    gemini_file,
                ]
            )
            raw = response.text.strip()
            if "\n" in raw:
                tags = [line.strip("-• \t") for line in raw.split("\n") if line.strip()]
            else:
                tags = [t.strip().lower() for t in raw.split(",")]

            all_tags.update([t for t in tags if t])

            os.remove(path)

        return list(all_tags)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))