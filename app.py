import asyncio
import os
import subprocess
import shutil

import edge_tts
import gradio as gr
import imageio_ffmpeg


# =========================================================
# 2 PHONG CÁCH GIỌNG DỰA TRÊN 2 FILE MẪU
# =========================================================

VOICE_STYLES = {
    "🎙️ Giọng 1 - Nhanh / sáng": {
        "voice": "vi-VN-HoaiMyNeural",
        "rate": {
            "0.75x": "-25%",
            "1x": "0%",
            "1.25x": "+25%",
            "1.5x": "+50%",
            "2x": "+100%"
        },
        "pitch": "+3Hz"
    },

    "🎙️ Giọng 2 - Trầm / chắc": {
        "voice": "vi-VN-NamMinhNeural",
        "rate": {
            "0.75x": "-25%",
            "1x": "0%",
            "1.25x": "+25%",
            "1.5x": "+50%",
            "2x": "+100%"
        },
        "pitch": "-5Hz"
    }
}


# =========================================================
# TẠO GIỌNG
# =========================================================

async def create_voice(text, style_name, speed, output_file):

    style = VOICE_STYLES[style_name]

    voice = style["voice"]
    rate = style["rate"][speed]
    pitch = style["pitch"]

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        pitch=pitch
    )

    await communicate.save(output_file)


# =========================================================
# TẠO VIDEO MP4 NỀN ĐEN
# =========================================================

def create_mp4(audio_file, video_file):

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    command = [
        ffmpeg,
        "-y",

        # Audio
        "-i", audio_file,

        # Video nền đen
        "-f", "lavfi",
        "-i", "color=c=black:s=1080x1920:r=30",

        # Độ dài video = độ dài audio
        "-shortest",

        # Video
        "-c:v", "libx264",
        "-preset", "medium",
        "-pix_fmt", "yuv420p",

        # Audio
        "-c:a", "aac",
        "-b:a", "192k",

        # Tương thích điện thoại
        "-movflags", "+faststart",

        video_file
    ]

    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.decode(
                "utf-8",
                errors="ignore"
            )
        )


# =========================================================
# XỬ LÝ TOÀN BỘ
# =========================================================

def generate_video(text, style_name, speed):

    if not text or not text.strip():
        raise gr.Error("Bạn chưa nhập nội dung.")

    audio_file = "voice_temp.mp3"
    video_file = "output.mp4"

    try:

        # Tạo audio
        asyncio.run(
            create_voice(
                text.strip(),
                style_name,
                speed,
                audio_file
            )
        )

        # Tạo MP4 nền đen
        create_mp4(
            audio_file,
            video_file
        )

        return video_file

    except Exception as e:
        raise gr.Error(
            f"Lỗi khi tạo video: {str(e)}"
        )

    finally:

        # Xóa MP3 tạm
        if os.path.exists(audio_file):
            try:
                os.remove(audio_file)
            except:
                pass


# =========================================================
# CSS
# =========================================================

css = """

/* Các ô chọn giọng */

.voice-radio label {
    border: 2px solid #555 !important;
    border-radius: 12px !important;
    padding: 14px !important;
    margin: 5px !important;
    transition: 0.2s !important;
}

/* Ô đang được chọn */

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


/* Nút tạo */

.generate-btn {
    font-size: 18px !important;
    font-weight: bold !important;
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

    # -----------------------------------------------------
    # NỘI DUNG
    # -----------------------------------------------------

    text_input = gr.Textbox(
        label="📝 Nội dung cần đọc",
        placeholder="Nhập nội dung quảng cáo của bạn...",
        lines=8
    )

    # -----------------------------------------------------
    # GIỌNG
    # -----------------------------------------------------

    voice_choice = gr.Radio(
        choices=list(VOICE_STYLES.keys()),
        value="🎙️ Giọng 1 - Nhanh / sáng",
        label="🎙️ Chọn giọng",
        elem_classes="voice-radio"
    )

    # -----------------------------------------------------
    # TỐC ĐỘ
    # -----------------------------------------------------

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

    # -----------------------------------------------------
    # NÚT
    # -----------------------------------------------------

    generate_button = gr.Button(
        "🎬 TẠO VIDEO MP4",
        variant="primary",
        elem_classes="generate-btn"
    )

    # -----------------------------------------------------
    # VIDEO
    # -----------------------------------------------------

    video_output = gr.Video(
        label="🎥 Video kết quả",
        format="mp4"
    )

    # -----------------------------------------------------
    # CLICK
    # -----------------------------------------------------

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
# CHẠY SERVER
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
