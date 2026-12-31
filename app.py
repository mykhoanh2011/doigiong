import asyncio
import os
import shutil
import subprocess
import gradio as gr
import edge_tts


# =========================================================
# 2 GIỌNG
# =========================================================

VOICE_STYLES = {
    "🎙️ Giọng 1 - Sáng / nhanh": {
        "voice": "vi-VN-HoaiMyNeural",
        "pitch": "+3Hz"
    },

    "🎙️ Giọng 2 - Trầm / chắc": {
        "voice": "vi-VN-NamMinhNeural",
        "pitch": "-5Hz"
    }
}


# =========================================================
# TẠO GIỌNG
# =========================================================

async def create_voice(text, voice_name, speed, output_mp3):

    style = VOICE_STYLES[voice_name]

    rate_map = {
        "0.75x": "-25%",
        "1x": "+0%",
        "1.25x": "+25%",
        "1.5x": "+50%",
        "2x": "+100%"
    }

    communicate = edge_tts.Communicate(
        text=text,
        voice=style["voice"],
        rate=rate_map[speed],
        pitch=style["pitch"]
    )

    await communicate.save(output_mp3)


# =========================================================
# MP3 -> MP4 NỀN ĐEN
# =========================================================

def make_mp4(mp3_file, mp4_file):

    ffmpeg = shutil.which("ffmpeg")

    if ffmpeg is None:
        raise RuntimeError(
            "Render chưa có FFmpeg. "
            "Hãy thêm FFmpeg vào môi trường Render."
        )

    command = [
        ffmpeg,
        "-y",

        # Audio
        "-i", mp3_file,

        # Video nền đen 1080x1920
        "-f", "lavfi",
        "-i", "color=c=black:s=1080x1920:r=30",

        # Video dài bằng audio
        "-shortest",

        # Video
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",

        # Audio
        "-c:a", "aac",
        "-b:a", "192k",

        # Tương thích điện thoại
        "-movflags", "+faststart",

        mp4_file
    ]

    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    if result.returncode != 0:
        error = result.stderr.decode(
            "utf-8",
            errors="ignore"
        )

        raise RuntimeError(error)


# =========================================================
# TẠO VIDEO
# =========================================================

def generate_video(text, voice_name, speed):

    if not text or not text.strip():
        raise gr.Error("Bạn chưa nhập nội dung.")

    mp3_file = "temp_voice.mp3"
    mp4_file = "output.mp4"

    try:

        # Tạo giọng
        asyncio.run(
            create_voice(
                text.strip(),
                voice_name,
                speed,
                mp3_file
            )
        )

        # Tạo MP4 nền đen
        make_mp4(
            mp3_file,
            mp4_file
        )

        return mp4_file

    except Exception as e:

        raise gr.Error(
            f"Lỗi: {str(e)}"
        )

    finally:

        if os.path.exists(mp3_file):
            try:
                os.remove(mp3_file)
            except:
                pass


# =========================================================
# CSS
# =========================================================

css = """

.voice-radio label {
    border: 2px solid #555 !important;
    border-radius: 12px !important;
    padding: 14px !important;
    margin: 5px !important;
}

/* Ô đang chọn */

.voice-radio label:has(input:checked) {
    border: 2px solid #00aaff !important;
    background: rgba(0, 170, 255, 0.12) !important;
}

/* Dấu tích */

.voice-radio label:has(input:checked)::after {
    content: "✓";
    float: right;
    font-size: 22px;
    font-weight: bold;
}

"""


# =========================================================
# GIAO DIỆN
# =========================================================

with gr.Blocks(
    title="AI Voice Video",
    css=css
) as demo:

    gr.Markdown(
        """
        # 🎙️ AI Voice Video

        Nhập nội dung → chọn giọng → chọn tốc độ → xuất MP4 nền đen.
        """
    )

    text_input = gr.Textbox(
        label="📝 Nội dung cần đọc",
        placeholder="Nhập nội dung quảng cáo...",
        lines=8
    )

    voice_choice = gr.Radio(
        choices=list(VOICE_STYLES.keys()),
        value="🎙️ Giọng 1 - Sáng / nhanh",
        label="🎙️ Chọn giọng",
        elem_classes="voice-radio"
    )

    speed_choice = gr.Radio(
        choices=[
            "0.75x",
            "1x",
            "1.25x",
            "1.5x",
            "2x"
        ],
        value="1x",
        label="⚡ Tốc độ đọc"
    )

    generate_button = gr.Button(
        "🎬 TẠO VIDEO MP4",
        variant="primary"
    )

    video_output = gr.Video(
        label="🎥 Video MP4",
        format="mp4"
    )

    generate_button.click(
        fn=generate_video,
        inputs=[
            text_input,
            voice_choice,
            speed_choice
        ],
        outputs=video_output
    )


# =========================================================
# CHẠY RENDER
# =========================================================

if __name__ == "__main__":

    port = int(
        os.environ.get(
            "PORT",
            7860
        )
    )

    demo.launch(
        server_name="0.0.0.0",
        server_port=port
    )
