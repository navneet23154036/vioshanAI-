import subprocess
import os

def create_reel(folder, song_path, text, num_images):
    base_dir = os.path.abspath(os.getcwd()).replace("\\", "/")
    input_file = f"{base_dir}/user_uploads/{folder}/input.txt"
    output_file = f"{base_dir}/static/reels/{folder}.mp4"
    song_path = os.path.abspath(song_path).replace("\\", "/")

    total_duration = num_images * 3
    font_path = "C\\:/Windows/Fonts/seguiemj.ttf" 
    clean_text = text.replace(":", "\\:").replace("'", "").replace('"', "")

    # THE FIX: Scale to fit 1080x1920 without cropping
    # This formula resizes the image while keeping its aspect ratio 
    # and adds black padding to the top/bottom or sides.
    video_filter = (
        "scale=1080:1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,"
        f"drawtext=fontfile='{font_path}':text='{clean_text}':fontcolor=white:fontsize=70:"
        "x=(w-text_w)/2:y=h-400:box=1:boxcolor=black@0.5:boxborderw=20,"
        "format=yuv420p"
    )

    command = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", input_file,
        "-i", song_path,
        "-vf", video_filter,
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-c:a", "aac",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-t", str(total_duration),
        "-pix_fmt", "yuv420p",
        "-r", "30",
        output_file
    ]

    subprocess.run(command)