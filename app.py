import asyncio
import os
import edge_tts
import gradio as gr

# Danh sách giọng đọc quảng cáo
VOICES = [
    "vi-VN-NamMinhNeural",  # Giọng nam trầm, ấm, uy tín
    "vi-VN-HoaiMyNeural",   # Giọng nữ nhẹ nhàng, truyền cảm
    "vi-VN-QueAnhNeural",   # Giọng nữ năng động, tươi vui
    "vi-VN-DieuNhiNeural",  # Giọng nữ ngọt ngào
    "vi-VN-LanAnhNeural",   # Giọng nữ chắc chắn, rõ ràng
]

async def text_to_speech(text, voice, rate):

    communicate = edge_tts.Communicate(text, voice)
    if rate != "1x":
        rate_str = rate.replace("x", "")
        communicate.set_property(f"rate{rate_str}")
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

if__name__ == "__main__":

    port = int(os.environ.get("PORT", 7860))

    free_port = port
    # Dùng mẹo để Render không báo lỗi cổng kín
    demo.launch(
        server_name="0.0.0.0",
        server_port=port
    )
