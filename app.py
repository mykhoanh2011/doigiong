import os
import asyncio
import subprocess
import edge_tts
import gradio as gr

async def text_to_speech(text, voice, speed):
    # Chuyển đổi tốc độ từ "1.2x" sang định dạng "+20%" của edge_tts
    speed_float = float(speed.replace("x", "").replace(",", "."))
    rate_percent = int((speed_float - 1.0) * 100)
    rate_str = f"+{rate_percent}%"

    mp3_file = "output.mp3"
    mp4_file = "output.mp4"

    # 1. Tạo file âm thanh MP3 với tốc độ đã chọn
    communicate = edge_tts.Communicate(text, voice, rate=rate_str)
    await communicate.save(mp3_file)

    # 2. Chuyển đổi MP3 sang MP4 (tạo nền đen) bằng ffmpeg
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "color=c=black:s=1280x720:r=24",
        "-i", mp3_file,
        "-c:v", "libx264", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-shortest",
        mp4_file
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return mp4_file

def wrapper(text, voice, speed):
    return asyncio.run(text_to_speech(text, voice, speed))

speeds = ["1x", "1,1x", "1,2x", "1,3x", "1,4x", "1,5x", "1,6x", "1,7x", "1,8x", "1,9x", "2x"]

io = gr.Interface(
    fn=wrapper,
    inputs=[
        gr.Textbox(label="Nhập văn bản", lines=4),
        gr.Dropdown(choices=["vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"], value="vi-VN-HoaiMyNeural", label="Chọn giọng"),
        gr.Dropdown(choices=speeds, value="1x", label="Tốc độ đọc")
    ],
    outputs=gr.Video(label="Video MP4 xuất ra")
)

io.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
