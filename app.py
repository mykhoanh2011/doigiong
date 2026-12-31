import asyncio
import os
import edge_tts
import gradio as gr

# =========================
# DANH SÁCH GIỌNG ĐỌC
# =========================

VOICES = {
    "🎙️ Nam Minh": "vi-VN-NamMinhNeural",
    "🎙️ Hoài My": "vi-VN-HoaiMyNeural",
}

# =========================
# TẠO GIỌNG NÓI
# =========================

async def text_to_speech(text, voice, rate):

    # Chuyển tốc độ sang định dạng Edge TTS
    rate_map = {
        "0.75x": "-25%",
        "1x": "0%",
        "1.25x": "+25%",
        "1.5x": "+50%",
        "2x": "+100%",
    }

    rate_str = rate_map[rate]

    communicate = edge_tts.Communicate(
        text,
        voice,
        rate=rate_str
    )

    output_file = "output.mp3"

    await communicate.save(output_file)

    return output_file


def wrapper(text, voice_name, rate):

    voice = VOICES[voice_name]

    return asyncio.run(
        text_to_speech(
            text,
            voice,
            rate
        )
    )


# =========================
# GIAO DIỆN
# =========================

css = """
/* Làm ô Radio dễ nhìn hơn */
.voice-radio label {
    border-radius: 10px !important;
    padding: 10px 14px !important;
    margin: 4px !important;
}

/* Ô đang được chọn */
.voice-radio input[type="radio"]:checked + span {
    font-weight: bold !important;
}
"""

with gr.Blocks(
    title="AI Voice Ads",
    css=css
) as demo:

    gr.Markdown(
        "# 🎙️ AI Voice Ads\n"
        "Tạo giọng đọc quảng cáo bằng AI"
    )

    # =========================
    # NHẬP NỘI DUNG
    # =========================

    text_input = gr.Textbox(
        label="📝 Nhập nội dung quảng cáo",
        placeholder="Ví dụ: Siêu ưu đãi cuối năm...",
        lines=5
    )

    # =========================
    # CHỌN GIỌNG
    # =========================

    voice_dropdown = gr.Radio(
        choices=list(VOICES.keys()),
        label="🎙️ Chọn giọng đọc",
        value="🎙️ Nam Minh",
        elem_classes="voice-radio"
    )

    # =========================
    # CHỌN TỐC ĐỘ
    # =========================

    rate_slider = gr.Radio(
        choices=[
            "0.75x",
            "1x",
            "1.25x",
            "1.5x",
            "2x"
        ],
        label="⚡ Tốc độ đọc",
        value="1x"
    )

    # =========================
    # NÚT TẠO
    # =========================

    submit_btn = gr.Button(
        "🎧 Tạo giọng đọc",
        variant="primary"
    )

    # =========================
    # AUDIO
    # =========================

    audio_output = gr.Audio(
        label="🔊 Bản thu âm",
        type="filepath"
    )

    # =========================
    # XỬ LÝ
    # =========================

    submit_btn.click(
        fn=wrapper,
        inputs=[
            text_input,
            voice_dropdown,
            rate_slider
        ],
        outputs=audio_output
    )


# =========================
# CHẠY SERVER
# =========================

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
