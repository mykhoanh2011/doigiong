import asyncio
import os
import edge_tts
import gradio as gr

VOICES = [
    "vi-VN-NamMinhNeural",
    "vi-VN-HoaiMyNeural",
    "vi-VN-QueAnhNeural",
    "vi-VN-DieuNhiNeural",
    "vi-VN-LanAnhNeural",
]

async def text_to_speech(text, voice, rate):
    if rate == "0.75x":
        rate_str = "-25%"
    elif rate == "1.25x":
        rate_str = "+25%"
    else:
        rate_str = "+0%"

    communicate = edge_tts.Communicate(
        text,
        voice,
        rate=rate_str
    )

    await communicate.save("output.mp3")
    return "output.mp3"

def wrapper(text, voice, rate):
    return asyncio.run(text_to_speech(text, voice, rate))

with gr.Blocks(title="AI Voice Ads") as demo:
    gr.Markdown("## 🎙️ Công cụ tạo giọng đọc quảng cáo")

    with gr.Row():
        text_input = gr.Textbox(
            label="Nhập nội dung quảng cáo",
            placeholder="Ví dụ: Siêu ưu đãi cuối năm...",
            lines=4
        )

        voice_dropdown = gr.Dropdown(
            choices=VOICES,
            label="Chọn chất giọng",
            value=VOICES[0]
        )

        rate_slider = gr.Radio(
            ["0.75x", "1x", "1.25x"],
            label="Tốc độ đọc",
            value="1x"
        )

    submit_btn = gr.Button("Tạo giọng đọc", variant="primary")

    audio_output = gr.Audio(
        label="Bản thu âm",
        type="filepath"
    )

    submit_btn.click(
        fn=wrapper,
        inputs=[text_input, voice_dropdown, rate_slider],
        outputs=audio_output
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))

    demo.launch(
        server_name="0.0.0.0",
        server_port=port
    )
