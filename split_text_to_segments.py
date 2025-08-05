import json
import os

def split_text_to_segments(full_text, segment_list, seg_seconds=30, total_seconds=None):
    """
    按句合并，每组时长不超过seg_seconds，保证每组是完整的话。
    segment_list: [{"text": ..., "start": ..., "end": ...}, ...]
    seg_seconds: 每组最大秒数
    total_seconds: 可选，总时长
    返回: 每组为 {"text": "...", "start": x, "end": y}
    """
    segments = []
    current_group = {
        "text": "",
        "start": None,
        "end": None
    }
    for seg in segment_list:
        seg_start = seg["start"]
        seg_end = seg["end"]
        seg_text = seg["text"]

        # 初始化start
        if current_group["start"] is None:
            current_group["start"] = seg_start

        # 如果当前片段加入后超过限制，则先保存当前，再新开
        if (current_group["end"] is not None and seg_end - current_group["start"] > seg_seconds):
            # 保存上一组
            segments.append({
                "text": current_group["text"].strip(),
                "start": current_group["start"],
                "end": current_group["end"]
            })
            # 新开一组
            current_group = {
                "text": seg_text,
                "start": seg_start,
                "end": seg_end
            }
        else:
            # 追加文本
            current_group["text"] += seg_text
            current_group["end"] = seg_end

    # 收尾
    if current_group["text"]:
        segments.append({
            "text": current_group["text"].strip(),
            "start": current_group["start"],
            "end": current_group["end"]
        })

    # 修正最后一段end
    if total_seconds and segments[-1]["end"] < total_seconds:
        segments[-1]["end"] = total_seconds

    return segments

# 兼容直接运行：python split_text_to_segments.py
if __name__ == '__main__':
    # 固定参数
    text_file = "subtitles/xfyun_output.txt"
    seg_seconds = 30
    total_seconds = 150
    output_json = "segments_demo.json"

    # 读取文本
    with open(text_file, "r", encoding="utf-8") as f:
        full_text = f.read().strip().replace('\n', '')

    # 调用函数获得segments
    segments = split_text_to_segments(full_text, seg_seconds, total_seconds)

    # 打印片段
    for idx, seg in enumerate(segments, 1):
        print(f"\n片段{idx}: {seg['start']}s ~ {seg['end']}s")
        print(seg['text'])

    # 保存到JSON
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)
    print(f"\n已完成，所有片段信息已保存到 {output_json}")
