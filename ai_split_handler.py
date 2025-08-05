import openai
import os
import json

openai.api_key = os.environ.get('DEEPSEEK_API_KEY')
openai.base_url = "https://api.deepseek.com"

def do_ai_split(segments, all_text, prompt):
    sys_prompt = (
        "你是一个视频字幕智能分段助手。"
        "segments输入为每个词的识别结果（包括开始时间start、结束时间end和词text），"
        "请根据我的剪辑要求，将词级分段合理组合成句级分段。并保留组合后的句子的第一个词的start和最后一个词的end"
        "每个新的分段对象必须包含start（第一个词的start）、end（最后一个词的end）、text（拼接后的句子）。"
        "输出为仅包含这些分段对象的JSON数组（不要多余内容）。"
    )
    user_content = (
        f"原始词级分段segments:\n{json.dumps(segments, ensure_ascii=False)}\n\n"
        f"视频全文text:\n{all_text}\n\n"
        f"剪辑要求：{prompt}\n"
        "请按要求将词组合成句或段，保持时间准确。只返回数组。"
    )
    try:
        response = openai.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_content}
            ],
            temperature=0.2,
            max_tokens=4096,
        )
        reply = response.choices[0].message.content.strip()
        # 去掉 markdown 包裹
        if reply.startswith("```json"):
            reply = reply.replace("```json", "").replace("```", "").strip()
        # 尝试解析
        result_segments = json.loads(reply)
        # 存储为segments_demo.json
        with open("temp/segments_demo.json", "w", encoding="utf-8") as f:
            json.dump(result_segments, f, ensure_ascii=False, indent=2)
        return result_segments
    except Exception as e:
        raise RuntimeError(f"LLM调用或结果解析失败: {str(e)}")
