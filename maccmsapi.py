import copy
import json
import os
import random
import re
from base64 import b64decode

import requests
from Crypto.Cipher import AES

# ==========配置==========
CLOUD_API_URL = "https://api.maccms.ai/sites.json"
CLOUD_ENCRYPT_KEY = b"maccms_rh_2024_s3cr3t_k3y!@#$%^&"

# 完整基础模板，每个分类文件都复制此模板，替换sites字段
base_template = {
    "spider": "",
    "wallpaper": "https://www.dmoe.cc/random.php",
    "sites": [],
    "parses": [
        {
            "name": "Json并发",
            "type": 2,
            "url": "Parallel"
        },
        {
            "name": "pangujiexi解析",
            "type": 2,
            "url": "shturl.cc/AzImUezun2WZxD8qCVcBBBXKBsSY",
            "ext": {
                "flag": ["qiyi","qq","letv","sohu","youku","mgtv","bilibili","wasu","xigua","1905"]
            }
        },
        {
            "name": "ckplayer解析",
            "type": 1,
            "url": "https://www.ckplayer.vip/jiexi/?url=",
            "ext": {
                "flag": ["qiyi","qq","letv","sohu","youku","mgtv","bilibili","wasu","xigua","1905"]
            }
        }
    ],
    "flags": [
        "youku","qq","iqiyi","qiyi","letv","sohu","tudou","pptv","mgtv","wasu","bilibili","le","duoduozy","renrenmi","xigua",
        "优酷","腾讯","爱奇艺","奇艺","乐视","搜狐","土豆","PPTV","芒果","华数","哔哩","1905"
    ],
    "lives": [
        {
            "name": "咪咕直播",
            "type": 0,
            "url": "https://gh-proxy.com/https://raw.githubusercontent.com/develop202/migu_video/refs/heads/main/interface.txt",
            "epg": "http://epg.51zmt.top:8000/api/diyp/?ch={name}&date={date}",
            "logo": "https://live.fanmingming.com/tv/{name}.png"
        },
        {
            "name": "直播二",
            "type": 0,
            "url": "https://gh-proxy.org/https://raw.githubusercontent.com/cqshushu/tvjk/main/all.txt",
            "epg": "http://epg.51zmt.top:8000/api/diyp/?ch={name}&date={date}",
            "logo": "https://live.fanmingming.com/tv/{name}.png"
        },
        {
            "name": "直播三",
            "type": 0,
            "url": "https://live.zbds.top/tv/iptv4.txt",
            "epg": "http://epg.51zmt.top:8000/api/diyp/?ch={name}&date={date}",
            "logo": "https://live.fanmingming.com/tv/{name}.png"
        }
    ],
    "ads": [
        "mimg.0c1q0l.cn","www.googletagmanager.com","www.google-analytics.com","mc.usihnbcq.cn","mg.g1mm3d.cn","mscs.svaeuzh.cn","cnzz.hhurm.com","tp.vinuxhome.com","cnzz.mmstat.com","shturl.cc/0PuzZba","s23.cnzz.com","z3.cnzz.com","c.cnzz.com","stj.v1vo.top","z12.cnzz.com","img.mosflower.cn","tips.gamevvip.com","ehwe.yhdtns.com","xdn.cqqc3.com","www.jixunkyy.cn","sp.chemacid.cn","hm.baidu.com","s9.cnzz.com","z6.cnzz.com","um.cavuc.com","mav.mavuz.com","wofwk.aoidf3.com","z5.cnzz.com","xc.hubeijieshikj.cn","tj.tianwenhu.com","xg.gars57.cn","k.jinxiuzhilv.com","cdn.bootcss.com","ppl.xunzhuo123.com","xomk.jiangjunmh.top","img.xunzhuo123.com","z1.cnzz.com","s13.cnzz.com","xg.huataisangao.cn","z7.cnzz.com","xg.huataisangao.cn","z2.cnzz.com","s96.cnzz.com","q11.cnzz.com","thy.dacedsfa.cn","xg.whsbpw.cn","s19.cnzz.com","z8.cnzz.com","s4.cnzz.com","f5w.as12df.top","ae01.alicdn.com","www.92424.cn","k.wudejia.com","vivovip.mmszxc.top","qiu.xixiqiu.com","cdnjs.hnfenxun.com","cms.qdwght.com"
    ]
}


def generateSiteKey(name: str) -> str:
    s = re.sub(r'[^\da-zA-Z]', '', name)
    s = s.lower().strip()
    if not s:
        s = f"site_{random.randint(1000,9999)}"
    return s


def aes256_cbc_decrypt(cipher_b64: str, iv_b64: str, key: bytes) -> str:
    if not isinstance(cipher_b64, str) or not isinstance(iv_b64, str):
        raise ValueError("加密数据和 IV 必须为 Base64 字符串")
    if len(key) not in (16, 24, 32):
        raise ValueError("AES 密钥长度无效")

    cipher_data = b64decode(cipher_b64, validate=True)
    iv = b64decode(iv_b64, validate=True)
    if len(iv) != AES.block_size:
        raise ValueError("AES IV 长度无效")
    if not cipher_data or len(cipher_data) % AES.block_size:
        raise ValueError("AES 密文长度无效")

    cipher = AES.new(key, AES.MODE_CBC, iv)
    plain = cipher.decrypt(cipher_data)
    pad_len = plain[-1]
    if pad_len < 1 or pad_len > AES.block_size or plain[-pad_len:] != bytes([pad_len]) * pad_len:
        raise ValueError("AES 解密后的 PKCS#7 填充无效")
    return plain[:-pad_len].decode("utf-8")


def buildSiteGroups(sourceSites):
    if not isinstance(sourceSites, list) or not sourceSites:
        raise ValueError("源数据必须为非空数组")

    groupByCategory = {}
    siteKeys = set()

    for index, item in enumerate(sourceSites):
        if not isinstance(item, dict):
            raise ValueError(f"源数据第 {index + 1} 项必须为对象")
        for field in ("name", "url", "category"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"源数据第 {index + 1} 项字段 {field} 无效")

        key = generateSiteKey(item["name"])
        if key in siteKeys:
            raise ValueError(f"源数据存在重复站点 key: {key}")
        siteKeys.add(key)

        row = {
            "key": key,
            "name": item["name"],
            "type": 1,
            "api": item["url"],
            "searchable": 1,
            "quickSearch": 1,
            "filterable": 1,
            "ext": "",
            "timeout": 10,
            "categories": []
        }
        groupByCategory.setdefault(item["category"], []).append(row)

    return groupByCategory


def writeSiteFiles(groupByCategory, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    filesToWrite = {}

    for catName, siteList in groupByCategory.items():
        fileData = copy.deepcopy(base_template)
        fileData["sites"] = siteList
        safeName = re.sub(r'[\/\\:*?"<>|]', '_', catName)
        fileName = f"{safeName}.json"
        if fileName in filesToWrite:
            raise ValueError(f"分类名称生成重复文件名: {fileName}")
        filesToWrite[fileName] = fileData

    generatedFiles = set()
    for fileName, fileData in filesToWrite.items():
        outFile = os.path.join(out_dir, fileName)
        with open(outFile, "w", encoding="utf-8") as f:
            json.dump(fileData, f, ensure_ascii=False, indent=2)
        generatedFiles.add(fileName)
        print(f"生成: {outFile}")

    for fileName in os.listdir(out_dir):
        if fileName.endswith(".json") and fileName not in generatedFiles:
            outFile = os.path.join(out_dir, fileName)
            if os.path.isfile(outFile):
                os.remove(outFile)
                print(f"删除过期文件: {outFile}")


def main():
    print(f"Fetch: {CLOUD_API_URL}")
    resp = requests.get(CLOUD_API_URL, timeout=15)
    resp.raise_for_status()
    payload = resp.json()

    if not isinstance(payload, dict) or "data" not in payload or "iv" not in payload:
        raise ValueError("远端数据格式错误，缺少 data / iv")

    decryptedText = aes256_cbc_decrypt(payload["data"], payload["iv"], CLOUD_ENCRYPT_KEY)
    sourceSites = json.loads(decryptedText)
    groupByCategory = buildSiteGroups(sourceSites)
    writeSiteFiles(groupByCategory, "public/static/tvbox/maccms")


if __name__ == "__main__":
    main()
