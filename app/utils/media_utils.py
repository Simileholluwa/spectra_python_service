from PIL import Image
import io
import subprocess
import base64
import math

def image_metadata(image_path: str) -> dict:
    with Image.open(image_path) as img:
        width, height = img.size
        resolution = width / height
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85, optimize=True)
        thumb_bytes = buf.getvalue()

    thumb = base64.b64encode(thumb_bytes).decode("utf-8")

    return {
        "resolution": f"{resolution:.4f}",
        "thumbnail": thumb,
    }


def format_duration(seconds: float) -> str:
    """Convert seconds to HH:MM:SS format."""
    seconds = int(math.floor(seconds))
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{minutes:02}:{secs:02}"

def video_metadata(video_path: str) -> dict:

    cmd_res = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,duration",
        "-of", "csv=p=0", video_path
    ]
    result = subprocess.run(cmd_res, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    width, height, duration = result.stdout.strip().split(",")
    resolution = int(width) / int(height)
    formatted_duration = format_duration(float(duration))

    cmd_thumb = [
        "ffmpeg", "-y", "-i", video_path, "-ss", "00:00:00.000",
        "-vframes", "1", "-q:v", "2", "-f", "image2pipe", "-vcodec",
        "mjpeg", "pipe:1"
    ]
    proc = subprocess.run(cmd_thumb, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    thumb_bytes = proc.stdout
    thumb = base64.b64encode(thumb_bytes).decode("utf-8")

    return {
        "resolution": f"{resolution:.4f}",
        "thumbnail": thumb,
        "videoDuration": formatted_duration
    }