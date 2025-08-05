import os
import subprocess

def extract_subtitle(input_video, srt_path):
    # 使用ffmpeg自动提取字幕流，输出为SRT
    cmd = f'ffmpeg -y -i "{input_video}" -map 0:s:0 "{srt_path}"'
    result = subprocess.run(cmd, shell=True)
    return os.path.exists(srt_path)

def txt2srt(txt_path, srt_path, video_duration=30):
    # 读取txt转成简单的单条SRT（整个视频一条字幕）
    with open(txt_path, "r", encoding="utf-8") as f:
        line = f.read().strip().replace('\n', '')
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(f"1\n00:00:00,000 --> 00:00:{str(video_duration).zfill(2)},000\n{line}\n")

def burn_subtitle(input_video, srt_path, output_video):
    # ffmpeg烧录字幕
    cmd = f'ffmpeg -y -i "{input_video}" -vf "subtitles={srt_path}:force_style=\'Fontsize=36,MarginV=40\'" "{output_video}"'
    print(f"执行：{cmd}")
    os.system(cmd)

def main():
    input_video = input("请输入视频文件路径: ").strip()
    base_name = os.path.splitext(os.path.basename(input_video))[0]
    output_video = f"{base_name}_subtitled.mp4"
    srt_path = f"{base_name}.srt"

    has_sub = input("该视频是否自带字幕？(y/n): ").strip().lower()

    if has_sub == 'y':
        print("尝试提取视频自带字幕...")
        ok = extract_subtitle(input_video, srt_path)
        if not ok:
            print("未能提取到字幕流，请确认视频是否有内嵌字幕。")
            return
    else:
        txt_path = input("请输入AI转写生成的字幕txt文件路径: ").strip()
        # 建议你用真实的该视频时长（秒），这里用30举例
        video_duration = int(input("请输入该视频时长（秒）: ").strip())
        txt2srt(txt_path, srt_path, video_duration)
        print(f"SRT字幕已由 {txt_path} 生成: {srt_path}")

    print("开始烧录字幕进视频...")
    burn_subtitle(input_video, srt_path, output_video)
    print(f"全部完成！输出视频文件: {output_video}")

if __name__ == "__main__":
    main()
