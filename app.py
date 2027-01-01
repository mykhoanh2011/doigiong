import os
import subprocess
import requests
import gradio as gr

API_KEY = os.environ.get("FPT_API_KEY")


def text_to_speech(text, voice, speed):
    if not API_KEY:
        raise gr.Error("Chưa có FPT_API_KEY")

    if not text.strip():
        raise gr.Error("Vui lòng nhập văn bản")

    url = "https://api.fpt.ai/hmi/tts/v5"

    headers = {
        "api-key": API_KEY,
        "voice": voice,
        "speed": str(speed)
    }

    response = requests.post(
        url,
        headers=headers,
        data=text.encode("utf-8")
    )

    if response.status_code != 200:
        raise gr.Error(
            f"FPT API lỗi: {response.status_code}\n{response.text}"
        )

    mp3_file = "temp.mp3"
    mp4_file = "output.mp4"

    with open(mp3_file, "wb") as f:
        f.write(response.content)

    # Kiểm tra file MP3
    if not os.path.exists(mp3_file) or os.path.getsize(mp3_file) == 0:
        raise gr.Error("Không tạo được file MP3")

    # Dùng ffmpeg ghép audio vào nền đen
    cmd = [
        "ffmpeg",
        "-y",
        "-f", "lavfi",
        "-i", "color=c=black:s=1280x720:r=24",
        "-i", mp3_file,
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-shortest",
        mp4_file,
    ]

    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    if result.returncode != 0:
        raise gr.Error(
            "FFmpeg lỗi:\n" + result.stderr[-2000:]
        )

    if not os.path.exists(mp4_file):
        raise gr.Error("Không tạo được file MP4")

    return mp4_file


speeds = [
    "0.8",
    "0.9",
    "1.0",
    "1.1",
    "1.2",
    "1.3",
    "1.4",
    "1.5"
]


io = gr.Interface(
    fn=text_to_speech,
    inputs=[
        gr.Textbox(
            label="Nhập văn bản",
            lines=4
        ),
        gr.Dropdown(
            choices=[
                "banmai",
                "leminh",
                "lanphuong",
                "manhcuong"
            ],
            value="banmai",
            label="Chọn giọng"
        ),
        gr.Dropdown(
            choices=speeds,
            value="1.0",
            label="Tốc độ đọc"
        ),
    ],
    outputs=gr.Video(
        label="Video MP4 xuất ra"
    ),
)


io.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860)),
)
