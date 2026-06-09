import requests
import time
import json

# ------------------- 已自动填好所有参数 -------------------
WXPUSHER_TOKEN = "AT_8wIHQAcqn9GKNWSb317AW2Zd5n0B6xKj"
WXPUSHER_UID = "UID_XzjBxMKrmAgvqeSmuDTAf4ZGNZO0"
X_USERNAME = "aleabitoreddit"
# --------------------------------------------------------

# 记录上次推文ID
LAST_ID_FILE = "last_id.txt"

def get_latest_tweet(username):
    # Nitter镜像，免VPN访问
    url = f"https://nitter.net/{username}/rss"
    try:
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            return None
        lines = r.text.splitlines()
        latest = ""
        link = ""
        for i, line in enumerate(lines):
            if "<title>" in line and "</title>" in line:
                latest = line.replace("<title>","").replace("</title>","")
            if "<link>" in line and "</link>" in line:
                link = line.replace("<link>","").replace("</link>","")
                break
        return {"text": latest, "link": link}
    except Exception as e:
        print("抓取出错：", e)
        return None

def send_wechat(title, content):
    url = "http://wxpusher.zjiecode.com/api/send/message"
    data = {
        "appToken": WXPUSHER_TOKEN,
        "content": content,
        "summary": title,
        "uids": [WXPUSHER_UID],
        "contentType": 1
    }
    try:
        r = requests.post(url, json=data, timeout=10)
        return r.json()
    except Exception as e:
        print("推送失败：", e)
        return None

def read_last_id():
    try:
        with open(LAST_ID_FILE, "r") as f:
            return f.read().strip()
    except:
        return ""

def write_last_id(tweet_id):
    with open(LAST_ID_FILE, "w") as f:
        f.write(tweet_id)

if __name__ == "__main__":
    last_id = read_last_id()
    tweet = get_latest_tweet(X_USERNAME)
    if tweet and tweet["link"] != last_id:
        # 检测到新推文，推送微信
        title = f"📢 {X_USERNAME} 发新推文了！"
        content = f"【推文内容】\n{tweet['text']}\n\n【链接】\n{tweet['link']}"
        send_wechat(title, content)
        print("已推送微信")
        write_last_id(tweet["link"])
    else:
        print("暂无新推文")
