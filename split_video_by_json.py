import os
import json

def split_video(input_video, segments, output_dir, base_name="output"):
    """
    按 segments 切割视频为竖版短片段。
    segments: [{"text": ..., "start": int, "end": int}]
    返回所有输出的mp4文件名
    """
    os.makedirs(output_dir, exist_ok=True)
    result_files = []
    for idx, seg in enumerate(segments, 1):
        out_video = os.path.join(output_dir, f"{base_name}_{idx}.mp4")
        start = seg["start"]
        duration = seg["end"] - seg["start"]
        cmd = f'ffmpeg -y -i "{input_video}" -ss {start} -t {duration} -c copy "{out_video}"'
        print(f"剪切片段{idx}: {cmd}")
        os.system(cmd)
        # 同步保存本片段文本
        with open(os.path.join(output_dir, f"{base_name}_{idx}.txt"), "w", encoding="utf-8") as f_txt:
            f_txt.write(seg["text"])
        result_files.append(out_video)
    print("\n全部视频片段输出完毕！")
    return result_files

# 脚本方式也支持直接用
if __name__ == "__main__":
    input_video = "input_videos/sample.mp4"     # 原始视频
    json_file = "segments_demo.json"            # 刚才生成的分段json
    output_dir = "outputs"                      # 输出目录

    with open(json_file, "r", encoding="utf-8") as f:
        segments = json.load(f)

    split_video(input_video, segments, output_dir, base_name="output")