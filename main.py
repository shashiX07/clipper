import os
import math
import subprocess

input_video = "input.mp4"
output_folder = "output"

os.makedirs(output_folder, exist_ok=True)


def get_video_duration(video_path):
    try:
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            video_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return float(result.stdout.strip())
    except Exception as e:
        print(f"[x] Error getting duration: {e}")
        return 0


duration = get_video_duration(input_video)

segment_length = 120  # 2 minutes
total_parts = math.ceil(duration / segment_length)

print(f"[+] Total duration: {duration:.2f} sec")
print(f"[+] Total clips: {total_parts}")


for i in range(total_parts):
    start_time = i * segment_length
    output_file = os.path.join(
        output_folder,
        f"part_{i+1}.mp4"
    )

    text = f"Part {i+1}"

    cmd = [
        "ffmpeg",
        "-y",

        "-ss", str(start_time),
        "-i", input_video,

        "-t", str(segment_length),

        "-vf",
        (
            "scale=1080:-1,"
            "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,"
            f"drawtext=text='{text}':"
            "fontfile=fonts/ARIAL.TTF:"
            "fontcolor=white:"
            "fontsize=60:"
            "x=(w-text_w)/2:"
            "y=470"
        ),

        "-map", "0:v:0",
        "-map", "0:a:0",


        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",

        "-c:a", "aac",
        "-b:a", "128k",
        "-ar", "44100",

        output_file
    ]

    print(f"[+] Creating {output_file}...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[x] Error creating {output_file}: {result.stderr}")
    else:
        print(f"[+] Created {output_file} successfully.")
print("[+] Process completed!")