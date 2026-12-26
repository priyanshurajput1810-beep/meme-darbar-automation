
import argparse
import subprocess
import json
from pathlib import Path

def create_reel(image, audio, output, duration=8):
    image = Path(image)
    audio = Path(audio)
    output = Path(output)

    if not image.exists():
        raise FileNotFoundError(f"Image not found: {image}")

    if not audio.exists():
        raise FileNotFoundError(f"Audio not found: {audio}")

    output.parent.mkdir(parents=True, exist_ok=True)

    fps = 30
    frames = duration * fps

    video_filter = (
        "scale=1080:1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,"
        f"zoompan=z='min(zoom+0.0005,1.03)':d={frames}:"
        "s=1080x1920:fps=30,"
        "format=yuv420p"
    )

    command = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(image),
        "-stream_loop", "-1", "-i", str(audio),
        "-t", str(duration),
        "-vf", video_filter,
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(output)
    ]

    subprocess.run(command, check=True)

    print(json.dumps({
        "status": "success",
        "output": str(output)
    }))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--audio", required=True)
    parser.add_argument("--output", default="reel.mp4")
    parser.add_argument("--duration", type=int, default=8)

    args = parser.parse_args()

    create_reel(
        args.image,
        args.audio,
        args.output,
        args.duration
    )
