import os
import subprocess
import requests
import gradio as gr

API_KEY = os.environ.get(
    "FPT_API_KEY"
)


def text_to_speech(text, voice, speed):
  url = "https://api.fpt.ai/hmi/tts/v5"
  headers = {"api-key": API_KEY, "voice": voice, "speed": speed}

  response = requests.post(url, headers=headers, data=text.encode("utf-8"))

  if response.status_code == 200:
    mp3_file = "temp.mp3"
    mp4_file = "output.mp4"

    with open(mp3_file, "wb") as f:
      f.write(response.content)

    # Dùng ffmpeg ghép audio vào nền đen
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        "color=c=black:s=1280x720:r=24",
        "-i",
        mp3_file,
        "-c:v",
        "libx264",
        "-tune",
        "stillimage",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-pix_fmt",
        "yuv420p",
        "-shortest",
        mp4_file,
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return mp4_file
  else:
    return None


speeds = ["0.8", "0.9", "1.0", "1.1", "1.2", "1.3", "1.4", "1.5"]

io = gr.Interface(
    fn=text_to_speech,
    inputs=[
        gr.Textbox(label="Nhập văn bản", lines=4),
        gr.Dropdown(
            choices=["banmai", "leminh", "lanphuong", "manhcuong"],
            value="banmai",
            label="Chọn giọng",
        ),
        gr.Dropdown(choices=speeds, value="1.0", label="Tốc độ đọc"),
    ],
    outputs=gr.Video(label="Video MP4 xuất ra"),
)

io.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860)),
)
