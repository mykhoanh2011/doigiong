import os
import asyncio
import edge_tts
import gradio as gr

async def text_to_speech(text, voice, speed):
    # Chuyển tốc độ 1.0x -> định dạng rate của Edge TTS
    speed_value = float(speed.replace("x", ""))
    rate_percent = int((speed_value - 1) * 100)

    if rate_percent == 0:
        rate = "+0%"
    else:
        rate = f"+{rate_percent}%"

    communicate = edge_tts.Communicate(
        text,
        voice,
        rate=rate
    )

    output_file = "output.mp3"
    await communicate.save(output_file)

    return output_file


def wrapper(text, voice, speed):
    return asyncio.run(
        text_to_speech(text, voice, speed)
    )


speed_choices = [
    "1x",
    "1.1x",
    "1.2x",
    "1.3x",
    "1.4x",
    "1.5x",
    "1.6x",
    "1.7x",
    "1.8x",
    "1.9x",
    "2x"
]


io = gr.Interface(
    fn=wrapper,

    inputs=[
        gr.Textbox(
            label="Nhập văn bản",
            lines=5
        ),

        gr.Dropdown(
            choices=[
                "vi-VN-HoaiMyNeural",
                "vi-VN-NamMinhNeural"
            ],
            value="vi-VN-NamMinhNeural",
            label="Chọn giọng"
        ),

        gr.Dropdown(
            choices=speed_choices,
            value="1x",
            label="Tốc độ nói"
        )
    ],

    outputs=gr.Audio(
        type="filepath",
        label="File âm thanh"
    ),

    title="Text to Speech"
)


io.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860))
)
