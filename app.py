import os
import asyncio
import edge_tts
import gradio as gr
async def text_to_speech(text, voice):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save("output.mp3")
    return "output.mp3"

def wrapper(text, voice):
    return asyncio.run(text_to_speech(text, voice))

io = gr.Interface(
    fn=wrapper,
    inputs=[gr.Textbox(label="Nhập văn bản"), gr.Dropdown(choices=["vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"], label="Chọn giọng")],
    outputs=gr.Audio(type="filepath")
)

io.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)).
