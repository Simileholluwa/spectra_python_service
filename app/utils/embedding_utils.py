from PIL import Image
import torch
import clip
import cv2
import numpy as np

# Load model once
device = "cuda" if torch.cuda.is_available() else "cpu"
clip_model, preprocess = clip.load("ViT-B/32", device=device)


def generate_embedding(file_path: str, content_type: str) -> np.ndarray:
    if "image" in content_type:
        return _process_image(file_path)
    elif "video" in content_type:
        return _process_video(file_path)
    else:
        raise ValueError("Unsupported content type. Must be 'image' or 'video'.")


def _process_image(file_path: str) -> np.ndarray:
    image = Image.open(file_path).convert("RGB")
    image_input = preprocess(image).unsqueeze(0).to(device)

    with torch.no_grad():
        image_features = clip_model.encode_image(image_input)

    return image_features.cpu().numpy().flatten()


def _process_video(file_path: str) -> np.ndarray:
    cap = cv2.VideoCapture(file_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total_frames < 3:
        frame_indices = [0]
    else:
        frame_indices = [
            total_frames // 4,
            total_frames // 2,
            3 * total_frames // 4,
        ]

    embeddings = []

    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            continue
        image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        image_input = preprocess(image).unsqueeze(0).to(device)

        with torch.no_grad():
            image_features = clip_model.encode_image(image_input)

        embeddings.append(image_features.cpu().numpy().flatten())

    cap.release()

    if not embeddings:
        raise RuntimeError("Failed to extract frames from video.")

    # Average the embeddings
    return np.mean(embeddings, axis=0)