# -*- coding: utf-8 -*-
import os
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

def get_txt_from_whisper(audio_path):
    """
    调用 OpenAI Whisper/GPT-4o-Transcribe 实现音频转写
    :param audio_path: 本地音频文件路径
    :return: 转写结果 dict，包括 'text' 及 segments (如果模型返回)
    """
    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"音频文件不存在: {audio_path}")

    with open(audio_path, "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model=os.environ.get('MODEL_NAME'),
            file=audio_file
        )
    # transcription 对象有 text 字段
    return {
        "text": transcription.text
        # OpenAI 官方 API 暂不直接返回时间戳分段（segments），如需可后处理
    }

# ============ 单独测试入口 ============
if __name__ == "__main__":
    audio_path = "temp/sample.wav"  # 改为你的实际路径
    result = get_txt_from_whisper(audio_path)
    print("全文转写结果：\n", result["text"])
