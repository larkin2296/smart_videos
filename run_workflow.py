# run_workflow.py
from extract_subtitle_or_audio import extract_audio
from transcribe_with_whisper import get_txt_from_xfyun, parse_xfyun_segments
# from split_text_to_segments import split_text_to_segments
from split_video_by_json import split_video
import subprocess
import json
from flask import jsonify

def get_video_duration(video_path):
    """返回视频总时长（单位：秒，int）"""
    result = subprocess.run([
        'ffprobe', '-v', 'error', '-show_entries',
        'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', video_path
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        return int(float(result.stdout))
    except:
        return 0

def workflow_parse_video(input_video, wav_path="temp/sample.wav", mode="xfyun"):
    """
    只做提取音频、转写，返回 parse_xfyun_segments 结果（并自动存temp/xfyun_segments.json）
    """
    extract_audio(input_video, wav_path)
    xf_result = get_txt_from_xfyun(wav_path)
    result = parse_xfyun_segments(xf_result, json_path="temp/xfyun_segments.json")
    return result

def workflow_split_video(input_video, segments, output_dir="outputs"):
    """
    用segments切分视频
    """
    split_video(input_video, segments, output_dir=output_dir)

# 保留 main 调试
if __name__ == "__main__":
    input_video = "./input_videos/sample.mp4"
    wav_path = "temp/sample.wav"
    segments = workflow_parse_video(input_video, wav_path, seg_seconds=30, total_seconds=60)
    workflow_split_video(input_video, segments, output_dir="outputs")
