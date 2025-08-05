# -*- coding: utf-8 -*-
import base64
import hashlib
import hmac
import json
import os
import time
import requests
import urllib

lfasr_host = 'https://raasr.xfyun.cn/v2/api'
api_upload = '/upload'
api_get_result = '/getResult'

class RequestApi(object):
    def __init__(self, appid, secret_key, upload_file_path):
        self.appid = appid
        self.secret_key = secret_key
        self.upload_file_path = upload_file_path
        self.ts = str(int(time.time()))
        self.signa = self.get_signa()

    def get_signa(self):
        appid = self.appid
        secret_key = self.secret_key
        m2 = hashlib.md5()
        m2.update((appid + self.ts).encode('utf-8'))
        md5 = m2.hexdigest()
        md5 = bytes(md5, encoding='utf-8')
        signa = hmac.new(secret_key.encode('utf-8'), md5, hashlib.sha1).digest()
        signa = base64.b64encode(signa)
        signa = str(signa, 'utf-8')
        return signa

    def upload(self):
        print("【1】开始上传音频文件：")
        upload_file_path = self.upload_file_path
        file_len = os.path.getsize(upload_file_path)
        file_name = os.path.basename(upload_file_path)

        param_dict = {
            'appId': self.appid,
            'signa': self.signa,
            'ts': self.ts,
            'fileSize': file_len,
            'fileName': file_name,
            'duration': "200"
        }
        print("upload参数：", param_dict)
        data = open(upload_file_path, 'rb').read(file_len)

        response = requests.post(
            url = lfasr_host + api_upload + "?" + urllib.parse.urlencode(param_dict),
            headers = {"Content-type":"application/json"},
            data=data
        )
        result = json.loads(response.text)
        print("upload resp:", result)
        return result

    def get_result(self):
        uploadresp = self.upload()
        orderId = uploadresp['content']['orderId']
        param_dict = {
            'appId': self.appid,
            'signa': self.signa,
            'ts': self.ts,
            'orderId': orderId,
            'resultType': "transfer,predict"
        }
        print("\n【2】查询转写结果：")
        status = 3
        while status == 3:
            response = requests.post(
                url = lfasr_host + api_get_result + "?" + urllib.parse.urlencode(param_dict),
                headers = {"Content-type":"application/json"}
            )
            result = json.loads(response.text)
            status = result['content']['orderInfo']['status']
            print("status =", status)
            if status == 4:
                break
            time.sleep(5)
        print("get_result resp:", result)
        return result

def parse_xfyun_json(result):
    """ 传入讯飞转写返回的result，返回全部识别出来的文本字符串 """
    all_text = ""
    try:
        order_result_str = result['content']['orderResult']
        order_result = json.loads(order_result_str)
        lattice = order_result.get("lattice", [])
        for seg in lattice:
            json_1best_str = seg.get("json_1best")
            if not json_1best_str:
                continue
            st = json.loads(json_1best_str).get("st", {})
            rt = st.get("rt", [])
            for rt_seg in rt:
                ws = rt_seg.get("ws", [])
                for word_block in ws:
                    for cw in word_block.get("cw", []):
                        all_text += cw.get("w", "")
    except Exception as e:
        print("处理讯飞返回文本出错：", e)
    return all_text

def parse_xfyun_segments(result, json_path="temp/xfyun_segments.json"):
    """
    解析讯飞返回的 result，提取每个词的时间戳和文本。
    返回 {"text": 所有拼接文本, "segments": [{"start": 秒, "end": 秒, "text": "词"}]}
    并保存到 temp/xfyun_segments.json
    """
    import json, os
    all_text = ""
    segments = []
    try:
        order_result_str = result['content']['orderResult']
        order_result = json.loads(order_result_str)
        lattice = order_result.get("lattice", [])
        for seg in lattice:
            json_1best_str = seg.get("json_1best")
            if not json_1best_str:
                continue
            st = json.loads(json_1best_str).get("st", {})
            bg = int(st.get("bg", 0))  # 段落开始帧，单位毫秒
            # 对于每个词
            for rt in st.get("rt", []):
                for ws in rt.get("ws", []):
                    # 计算词的绝对时间（ms）
                    wb = int(ws.get("wb", 0))   # 相对段落起始帧
                    we = int(ws.get("we", 0))   # 相对段落起始帧
                    for cw in ws.get("cw", []):
                        word = cw.get("w", "")
                        # 开始/结束秒数 = (段落bg + 词相对wb/we*10ms) / 1000
                        start = (bg + wb * 10) // 1000
                        end = (bg + we * 10) // 1000
                        segments.append({
                            "start": start,
                            "end": end,
                            "text": word
                        })
                        all_text += word
        # 保存json
        os.makedirs(os.path.dirname(json_path), exist_ok=True)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({"text": all_text, "segments": segments}, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("处理讯飞返回文本出错：", e)
    return {"text": all_text, "segments": segments}

def save_xfyun_result_to_txt(result, output_txt_path='subtitles/xfyun_output.txt'):
    all_text = parse_xfyun_json(result)
    with open(output_txt_path, 'w', encoding='utf-8') as f:
        f.write(all_text)
    print(f"已保存转写文本到 {output_txt_path}")

# ========= 你要给主流程调用的函数 =========
def get_txt_from_xfyun(wav_path):
    api = RequestApi(appid=os.environ.get('XF_APPID'), secret_key=os.environ.get('XF_SECRET'), upload_file_path=wav_path)
    result = api.get_result()
    return result   # 返回原始 result

# ========= 单独测试用入口 =========
if __name__ == '__main__':
    audio_file = "temp/sample.wav"  # 修改为你实际的音频路径
    if not os.path.isfile(audio_file):
        print(f"音频文件不存在: {audio_file}")
        exit(1)
    txt = get_txt_from_xfyun(audio_file)
    print(txt)
    # 需要也可保存为txt文件
    # save_xfyun_result_to_txt(result)
