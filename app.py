import os
import asyncio
import subprocess
import edge_tts
import gradio as gr

async def text_to_speech(text, voice, speed):
    speed = float(speed.replace("x", "").replace(",", "."))
    rate = f"+{int((speed - 1) * 100)}%"

    mp3 = "output.mp3"
    mp4 = "output.mp4"

    await edge_tts.Communicate(
        text, voice, rate=rate
    ).save(mp3)

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "color=c=black:s=1280x720:r=24",
        "-i", mp3,
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-shortest",
        mp4
    ], check=True)

    return mp4

def wrapper(text, voice, speed):
    return asyncio.run(text_to_speech(text, voice, speed))

speeds = [
    "1x", "1,1x", "1,2x", "1,3x", "1,4x",
    "1,5x", "1,6x", "1,7x", "1,8x", "1,9x", "2x"
]

io = gr.Interface(
    fn=wrapper,
    inputs=[
        gr.Textbox(label="Nhập văn bản"),
        gr.Dropdown(
            ["vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"],
            value="vi-VN-HoaiMyNeural",
            label="Chọn giọng"
        ),
        gr.Dropdown(
            speeds,
            value="1x",
            label="Tốc độ đọc"
        )
    ],
    outputs=gr.Video(label="Video MP4")
)

io.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860))
)
