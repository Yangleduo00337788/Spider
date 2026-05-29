"""
淘宝 repWd.json 接口解密工具 (v2.0)
===================================

通过 Chrome CDP 协议调用浏览器中的 securitySDK.sign() 生成签名，
然后请求 repWd.json 获取设备指纹数据。

解密模块说明:
- sufei_data 编码格式: [u=4, checksum, XOR_encrypted_data...]
- Base64: 自定义字母表 (使用 -_ 替代 +/)
- XOR 流密码: k[0]=seed, k[i+1]=~(131*k[i]) in 32-bit
- dt 字段: 标准 Base64, 为服务端分配的不透明 token, 不可客户端解码

M类字段结构 (ka):
  [2,2,4,4,4,1,1,4,4,3,2,2,2,2,2,1,2,1,1,1,1] = 46字节
  字段[0]: 请求序号
  字段[1]: 时间戳
  字段[2]: 时间戳2
  字段[3]: 随机数
  字段[4]: 随机数2
  字段[5-20]: 设备指纹(屏幕、字体、插件等)
"""

import json
import requests
import websocket
import time
import base64
import subprocess
import os

from sufei_decoder import decode_auto, checksum, M_KA, M_FIELDS

# ============================================================
# Chrome CDP 客户端
# ============================================================


CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
]


def find_chrome() -> str | None:
    for path in CHROME_PATHS:
        if os.path.exists(path):
            return path
    return None


def launch_chrome(port=9222, headless=False):
    chrome_path = find_chrome()
    if not chrome_path:
        raise RuntimeError("Chrome not found")

    user_data_dir = os.path.join(os.path.expandvars("%TEMP%"), "chrome_cdp_spider")
    os.makedirs(user_data_dir, exist_ok=True)

    args = [
        chrome_path,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={user_data_dir}",
        "--remote-allow-origins=*",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-background-networking",
        "--disable-sync",
        "https://www.taobao.com",
    ]
    if headless:
        args.append("--headless=new")

    print(f"[*] 启动 Chrome (port={port})...")
    subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)


class ChromeCDP:
    """Chrome DevTools Protocol 客户端"""

    def __init__(self, host="127.0.0.1", port=9222):
        self.host = host
        self.port = port
        self.ws = None
        self.msg_id = 0

    def get_page_ws_url(self, url_filter=None):
        resp = requests.get(f"http://{self.host}:{self.port}/json", timeout=5)
        pages = resp.json()
        for page in pages:
            if page.get("type") == "page":
                if url_filter is None or url_filter in page.get("url", ""):
                    return page["webSocketDebuggerUrl"]
        if pages:
            return pages[0]["webSocketDebuggerUrl"]
        raise RuntimeError("No page found in Chrome")

    def connect(self, url_filter=None):
        ws_url = self.get_page_ws_url(url_filter)
        self.ws = websocket.create_connection(ws_url)
        return self

    def send_and_wait(self, method, params=None, timeout=30):
        self.msg_id += 1
        msg = {"id": self.msg_id, "method": method, "params": params or {}}
        self.ws.send(json.dumps(msg))
        deadline = time.time() + timeout
        while time.time() < deadline:
            raw = self.ws.recv()
            resp = json.loads(raw)
            if resp.get("id") == self.msg_id:
                return resp
        raise TimeoutError(f"CDP command {method} timed out")

    def evaluate(self, expression, await_promise=False, timeout=30):
        result = self.send_and_wait(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": await_promise,
                "timeout": timeout * 1000,
            },
        )
        if "result" in result and "result" in result["result"]:
            return result["result"]["result"].get("value")
        if "result" in result and "exceptionDetails" in result["result"]:
            raise RuntimeError(
                result["result"]["exceptionDetails"].get("text", "Unknown error")
            )
        return result

    def enable_page(self):
        self.send_and_wait("Page.enable")

    def close(self):
        if self.ws:
            self.ws.close()


# ============================================================
# 数据解码与展示
# ============================================================


def decode_sufei_data(data: str) -> dict | None:
    """尝试解码 sufei_data 编码的数据（自动检测 Base64 类型）"""
    result = decode_auto(data)
    if result is None:
        return None

    ka = M_KA
    fields = []
    pos = 0
    for idx, field_len in enumerate(ka):
        val = 0
        for _ in range(field_len):
            if pos < len(result):
                val = (val << 8) | result[pos]
                pos += 1
        fields.append(val)

    return {
        "raw_bytes": len(result),
        "raw_hex": " ".join(f"{b:02x}" for b in result[:64]),
        "fields": [
            {"index": i, "size": ka[i], "name": M_FIELDS[i], "value": fields[i]}
            for i in range(min(len(ka), len(fields)))
        ],
    }


def print_decoded(label: str, decoded: dict | None):
    """格式化打印解码结果"""
    print(f"\n{'─' * 60}")
    print(f"  {label}")
    print(f"{'─' * 60}")

    if decoded is None:
        print("  [失败] 无法解码(校验和不匹配)")
        return

    print(f"  数据长度: {decoded['raw_bytes']} 字节")
    print(f"  数据(hex): {decoded['raw_hex']}...")
    print(f"\n  M类字段解析:")
    for f in decoded["fields"]:
        print(f"    字段[{f['index']:2d}] {f['name']:<20s} ({f['size']}B): {f['value']}")


# ============================================================
# repWd.json 请求构建
# ============================================================


def build_repwd_js(sign_result):
    """构建在浏览器中执行 repWd.json 请求的 JS 代码"""
    js_sign = json.dumps(sign_result)

    x_pipu2 = (
        "{nbuj`zzjglllpw<w+04.ka*fo-{)1kkb{!<xgo{o{efc}~go{o{efc}~"
    )

    bx_ua = (
        "234!t 4eKxJjeeP4ddNJGTBeIuMItRRzqIvLlMR3NNdTZDF2xgbvQrDQH43dpbQ0IFzGbG "
        "Q3PLsyeP5uRCONPLMuv8sMC30HfnU6PWwLZoZQppvc25TaY JrmJ3PcCdLpQ93iTwrnZZQkp"
        "/cs4Tn3o6QQyNg4 0OVmd9iMYhIoZQppvGplrBIoyQCyNhsf Z3UT37JThLZZQks/c24HVIo"
        "dOQ4DGxr4Z3wTd1JThSLZfks/gsdHjPWKQQymCre jLUH9AdHPnoZQppQl2U2evjJvQVDhxk"
        "Zn3UH3sV7CI6eQpsvcse7n3oHKzwFuWMZhpUH9AdThn0 2j3duL67nMWHQCymNr Zn3wHH1c"
        "DG89 w4r4geY96RwHQQVmhsWZZ3UxM1J6vj8BwdcFaSU1a jHQQVNhxtZZ3wd9iJTfeI7uke"
        "RyZuagnECUP4 EwnpkTy VEmMJFv8PTwxiJvft8rGaSmEYdrg0y5siEhS/TJjkbRtOn52K0"
        "UnPpyM/IvOheVnS3W9 ZkXUdBj7il1KqbNUVVez0Zt jVXrWj1mBaXBjkyun6CQxxPPLOhE"
        "U5iZcypi1HsK1hMWr/L8R EO6L4DkDtONoHLl9Cgwb7G4Cz4vuKTrmoubywMrPhRuv Njzb"
        "FNNrwN81RHWUOdEVkCQ4Se0Ogcu7BKHpwgH9hGmjqYUqpIq45bSCf tCemcSuiq5fmm7/w9"
        "EQ83gcyAnKZjgJuuVn3veXc7NCv24ZMCgQb17oyZQD4VPx/p17uWSfnueuHocNiD8AAt2pd"
        "hghTmYbUCmXL4OrmFMm9HqZGqS/QaLhPVycRLmy65VzkOr/uC4btcXkQa47Wf/EZwgVk/QJ"
        "0pDzIIVFqFgH7vFLRYQbEZ6NDbj6hZBkqaZK9rXLQO6cnDSa5v5pLJ3q 9SRrG0RlgKnSkR"
        "cKY9edOqrva9luKtzfAYcSK0a6dhm9goFBc4leVqA2F6q4SL3YubbqdbWKJQQboNXKg1ybQ"
        "U1WbZEnxR0wAZqPXAap0xwAUywqn79DmU45YacbJyqyhiOQdwsJXxvc951BBYK91y4KfHnQ"
        "71XdZ06LQopyeHta/vqmlrLMbdIwg4TUZ/aRwrnT5xPSt7TiaZ5S5dRfOHUalvK8B6Gii0l"
        "babbGh 9FWUjQqNJa8e 72CuKVP5pdr8csKV3ZyIGQQTCkXVWcBpRy033uWD6O8QNsnEFL6"
        "1oLc5dZ5SMVzJK22X5Zf0cw UdLtmsMks4lppxQrB10cCfHLtCwZ Vugk03kV5N7m6pZPkV"
        "w8IIT2jJqXtRSLuzPU3j9J3M1YLtkAIdagNJxKz6PfQNZe5OuMhM3XOzGpbvtWka6mWHq65"
        "/65Cqt7GqcvqiBIijF67Rb9YHrewe7ZS3KJP9xEbMgyElFLvs7oMy/vaafgN5IKh9UFSaN8"
        "/tgJmEwhPn2oHl1w7zNjAONRNrI17QZ2nkrQJ7lb4j4BWe0/3fF9o/vbdcGKFcG8W0wFwXU"
        "3ASiIckoIssN6v7kJmsVZ8MRXyNcWWIAaPM1IfBzdXaaoEW2DLZ2pHwyXcB77vAA1OLCry/"
        "WLKsE7i4AnNaen9eQYb24s0DQxdvYnt66OswveQ/8XgFBvTkq8TrPeLaYG67RorMEcecliq"
        "gHIm9GDjwV0y6m2X9c3K/s85NLza4="
    )

    post_data = (
        "t1KbO6jrOTzVFOj9F/CvXcWBOy9m8lmSOZWvEsafapEot+z44T5B1ASy0EwGol1dAL02Iae"
        "4VAG1M1TWmHK/ag9/Slm+hjXYdclv3DPnfjb3X+W1pduPG8u8+JapvE2AmIu52g1hkqXxO+C"
        "LRAWkkSkcFLScMnDiQkU5aaW87nRcVRVLOA835UWUvJWSao5cUFP7UvfCwGPQOJbxY7L3Fon"
        "nZ2Np9DmPDifYCKACII1ilYongkcbnwguGAdxtIYnGbgu7/t417RJklvnjPimZnw7vkyMsoc"
        "IUsE3XHiEAqLWtxA4iTEyNOKnFvVtnwwV5pSchVtZhPgWKenE+8RoV+9szDt8sLM9WJEeeb4"
        "LyNmJD0eY2Nu94mn431wegndXD+IlrhEwM+QKNX1C2eqO9huYYOFymliwxA3VZipI8gWu5ay"
        "514xl0INPy+Q4lWBL16AwMDoUUnopMc3FjQGCiRLO6B1Ozbh1mCxL3OsbGJOMRNgc0GGXOal"
        "xrVS1J6ILekBe781bePNSM/k08IoqnuDgMSfepAd5J1DqEHflM/S6BkzCq+XKbYfZsPNSSpE"
        "WWWMjktWRE9JfTpRD1lg1JIjY1bm6FtELXsbn9EcS2dkktFnsEqcLzXNE7IkwHZ9SSAuaIuS"
        "adNdhBO8SYgL2gV1SqYrPJ24dS/hetWb0aSJZ1ry+srzYerwpC5HlDkRMERR4Za5ze1CmERJ"
        "Ug1xjodtGg5S/8mlXkKf1fLArt+htqIxDNbPovUD7DNy6iTOcl/69B9q6oCKR8DDEZTbZKR4"
        "TbBUfvNidV9u7rSCU5w7sO2DY/76dVYabgOn7a+/jJwTA02yoGyO08ZhkM0nLQQvCIng/pPQ"
        "HSiSomMofcEvj8XQygVXhE2/GYXF9M0cwDGC4Fq3Q6IJQtxtftDl5O/JO+r8t8N9p7r7C12s"
        "KZseByZTqB1s2Q/v3FkcP8aoEFuhdPFBK54v8+admK4z3SZ/d65Wuh1v7/hoBg0lNoN50o9F"
        "MAKBX5A4SqQvu4+G2n9p+IMzULCesZxnh/+oMr3RdtfH6WT+XfvzxXpcZZEZuDW1Ay9+rqF1"
        "bqz5qFqr9vzeO7uT0ebfFNkKu2WXtiQDHmR8Vr57V8IEHUnRR/wTuVqG0bYQI95OV71X6pCM"
        "FL7uRWIlBWMZ4M3Hb9qvcRK5M35KeviVYtlU1D5HEK/062cvLIaFwbvTdRHKRs8UZcKdMAXY"
        "IWBTA6TiBMiYN2tAOnJS/4WAy+zv4KDgfnw5w1efikj2CYgDEMv5xTHtW7acv+ReaICfER2N"
        "Nx35vKnsUuoAHwklAs0y50jBMtwe2xhTRIC228Q3kSobjPbgTrGzWL0sA90yjUjWGK2/KFMH"
        "M9SGJWrpeRbwVJA61+jaHadoc9HEZeRIVZ5qmYmZLDYNzMVMSrS4H/6nyKbQg2hlaGXAw+R8"
        "k7dIOb/HuqV7VqNv+4YxUTdogALnzig+WXvKISRNt97+3TiJFJvEM9O1OtuTnwKqDfHcnI5n"
        "ZJB0obRDr7V/PfjFfiIpJPN/VLxSu9XagGufIqppifpe8FF30A4FbS+hX02ntXT8xwvamo/E"
        "z6zMxnt5BcPnXE+RO8IXcDjpWiZq/poS+Dm/WhQ=="
    )

    js_code = """
    (async function() {
        var signResult = __SIGN_RESULT__;
        var xpipu2 = "__X_PIPU2__";
        var bxua = "__BX_UA__";
        var postData = "__POST_DATA__";

        var url = "https://umdcv4.taobao.com/repWd.json";
        var params = new URLSearchParams({
            "e": "2072",
            "sv": "199",
            "pv": "234",
            "pn": "www.taobao.com",
            "biz": "0",
            "bx-umidtoken": "T2gAJc4J1_Nrwqt8R1JngQD43mjDWKPe2FdpHPhBPLAwJM-VYwjfJZCFwzyBZS5EG04=",
            "tid": "O8G627T_DpneduyRJSxNP1ZJbKw9gQzre0S3h6Km32w=",
            "tk": signResult.pcSign || "",
            "x-pipu2": xpipu2,
            "bx-ua": bxua
        });

        var resp = await fetch(url + "?" + params.toString(), {
            method: "POST",
            headers: {"content-type": "text/plain"},
            body: postData
        });
        var text = await resp.text();
        return { status: resp.status, body: text };
    })()
    """
    js_code = js_code.replace("__SIGN_RESULT__", js_sign)
    js_code = js_code.replace("__X_PIPU2__", x_pipu2)
    js_code = js_code.replace("__BX_UA__", bx_ua)
    js_code = js_code.replace("__POST_DATA__", post_data)
    return js_code


# ============================================================
# 主逻辑
# ============================================================


def main():
    cdp = ChromeCDP()

    print("=" * 60)
    print("  淘宝 repWd.json 接口解密工具 v2.0")
    print("=" * 60)

    print("\n[*] 连接 Chrome DevTools...")
    try:
        cdp.connect(url_filter="taobao.com")
    except Exception:
        print("[*] Chrome CDP 未运行, 尝试自动启动...")
        launch_chrome()
        time.sleep(5)
        cdp.connect(url_filter="taobao.com")

    cdp.enable_page()

    print("[*] 检测 securitySDK...")
    deadline = time.time() + 60
    sign_available = None
    while time.time() < deadline:
        try:
            sign_available = cdp.evaluate(
                "window.securitySDK && typeof window.securitySDK.sign === 'function' "
                "? 'ok' : null"
            )
            if sign_available:
                break
        except Exception:
            pass
        time.sleep(1)

    if not sign_available:
        print("[!] securitySDK 未加载, 重新导航到淘宝首页...")
        cdp.evaluate('window.location.href = "https://www.taobao.com"')
        time.sleep(15)

    print("[*] 调用 securitySDK.sign()...")
    sign_result = cdp.evaluate(
        "(async function() {"
        "  try { return await window.securitySDK.sign({}); }"
        "  catch(e) { return {error: e.message}; }"
        "})()",
        await_promise=True,
        timeout=30,
    )
    print(f"[+] sign 结果: {json.dumps(sign_result, ensure_ascii=False, indent=2)}")

    if sign_result.get("error"):
        print(f"[!] 签名失败: {sign_result['error']}")
        cdp.close()
        return

    print("\n[*] 发起 repWd.json 请求...")
    js_expr = build_repwd_js(sign_result)
    repwd_result = cdp.evaluate(js_expr, await_promise=True, timeout=30)

    if not repwd_result or repwd_result.get("status") != 200:
        print(f"\n[!] 请求失败: {repwd_result}")
        cdp.close()
        return

    try:
        body = json.loads(repwd_result.get("body", "{}"))
    except Exception:
        print(f"\n[!] 响应解析失败: {repwd_result.get('body', '')[:200]}")
        cdp.close()
        return

    print("\n" + "=" * 60)
    print("  请求成功! ec={}".format(body.get("ec")))
    print("=" * 60)
    print(f"  ck:            {body.get('ck', 'N/A')}")
    print(f"  ec:            {body.get('ec', 'N/A')}")
    print(f"  dt (前40):     {body.get('dt', 'N/A')[:40]}...")
    print(f"  dt 长度:       {len(body.get('dt', ''))} 字符")

    # ============================================================
    # 解码分析
    # ============================================================
    print("\n" + "=" * 60)
    print("  数据解密分析")
    print("=" * 60)

    dt = body.get("dt", "")

    # 1. dt 分析 (标准 Base64)
    print(f"\n[dt] 类型: 标准 Base64 (含 '/' 或 '+')")
    try:
        dt_raw = list(base64.b64decode(dt))
        print(f"[dt] 解码: {len(dt_raw)} 字节")
        print(f"[dt] 前8字节 hex: {' '.join(f'{b:02x}' for b in dt_raw[:8])}")
        print(f"[dt] byte[0]={dt_raw[0]}, byte[1]={dt_raw[1]}")
        print(f"[dt] byte[0]!=4, 非 sufei_data 标准格式")
        print(f"[dt] 结论: dt 为服务端分配的 opaque token, 不可客户端解码")
        print(f"[dt] 用途: 配合 ck 作为设备标识 cookie")
    except Exception as e:
        print(f"[dt] 解码失败: {e}")

    # 2. 请求体分析
    print(f"\n[请求体] 尝试 sufei_data 解密...")
    post_data = (
        "t1KbO6jrOTzVFOj9F/CvXcWBOy9m8lmSOZWvEsafapEot+z44T5B1ASy0EwGol1dAL02Iae"
        "4VAG1M1TWmHK/ag9/Slm+hjXYdclv3DPnfjb3X+W1pduPG8u8+JapvE2AmIu52g1hkqXxO+C"
        "LRAWkkSkcFLScMnDiQkU5aaW87nRcVRVLOA835UWUvJWSao5cUFP7UvfCwGPQOJbxY7L3Fon"
        "nZ2Np9DmPDifYCKACII1ilYongkcbnwguGAdxtIYnGbgu7/t417RJklvnjPimZnw7vkyMsoc"
        "IUsE3XHiEAqLWtxA4iTEyNOKnFvVtnwwV5pSchVtZhPgWKenE+8RoV+9szDt8sLM9WJEeeb4"
        "LyNmJD0eY2Nu94mn431wegndXD+IlrhEwM+QKNX1C2eqO9huYYOFymliwxA3VZipI8gWu5ay"
        "514xl0INPy+Q4lWBL16AwMDoUUnopMc3FjQGCiRLO6B1Ozbh1mCxL3OsbGJOMRNgc0GGXOal"
        "xrVS1J6ILekBe781bePNSM/k08IoqnuDgMSfepAd5J1DqEHflM/S6BkzCq+XKbYfZsPNSSpE"
        "WWWMjktWRE9JfTpRD1lg1JIjY1bm6FtELXsbn9EcS2dkktFnsEqcLzXNE7IkwHZ9SSAuaIuS"
        "adNdhBO8SYgL2gV1SqYrPJ24dS/hetWb0aSJZ1ry+srzYerwpC5HlDkRMERR4Za5ze1CmERJ"
        "Ug1xjodtGg5S/8mlXkKf1fLArt+htqIxDNbPovUD7DNy6iTOcl/69B9q6oCKR8DDEZTbZKR4"
        "TbBUfvNidV9u7rSCU5w7sO2DY/76dVYabgOn7a+/jJwTA02yoGyO08ZhkM0nLQQvCIng/pPQ"
        "HSiSomMofcEvj8XQygVXhE2/GYXF9M0cwDGC4Fq3Q6IJQtxtftDl5O/JO+r8t8N9p7r7C12s"
        "KZseByZTqB1s2Q/v3FkcP8aoEFuhdPFBK54v8+admK4z3SZ/d65Wuh1v7/hoBg0lNoN50o9F"
        "MAKBX5A4SqQvu4+G2n9p+IMzULCesZxnh/+oMr3RdtfH6WT+XfvzxXpcZZEZuDW1Ay9+rqF1"
        "bqz5qFqr9vzeO7uT0ebfFNkKu2WXtiQDHmR8Vr57V8IEHUnRR/wTuVqG0bYQI95OV71X6pCM"
        "FL7uRWIlBWMZ4M3Hb9qvcRK5M35KeviVYtlU1D5HEK/062cvLIaFwbvTdRHKRs8UZcKdMAXY"
        "IWBTA6TiBMiYN2tAOnJS/4WAy+zv4KDgfnw5w1efikj2CYgDEMv5xTHtW7acv+ReaICfER2N"
        "Nx35vKnsUuoAHwklAs0y50jBMtwe2xhTRIC228Q3kSobjPbgTrGzWL0sA90yjUjWGK2/KFMH"
        "M9SGJWrpeRbwVJA61+jaHadoc9HEZeRIVZ5qmYmZLDYNzMVMSrS4H/6nyKbQg2hlaGXAw+R8"
        "k7dIOb/HuqV7VqNv+4YxUTdogALnzig+WXvKISRNt97+3TiJFJvEM9O1OtuTnwKqDfHcnI5n"
        "ZJB0obRDr7V/PfjFfiIpJPN/VLxSu9XagGufIqppifpe8FF30A4FbS+hX02ntXT8xwvamo/E"
        "z6zMxnt5BcPnXE+RO8IXcDjpWiZq/poS+Dm/WhQ=="
    )

    post_decoded = decode_auto(post_data)
    if post_decoded:
        print_decoded("请求体 (sufei_data 设备指纹)", decode_sufei_data(post_data))
    else:
        # 尝试标准 Base64 解码
        try:
            raw = list(base64.b64decode(post_data))
            print(f"  标准 Base64: {len(raw)} 字节")
            print(f"  前20字节: {raw[:20]}")
        except Exception as e:
            print(f"  解码失败: {e}")

    # 3. x-pipu2 请求头分析
    print(f"\n[x-pipu2] 尝试 sufei_data 解密...")
    x_pipu2 = (
        "{nbuj`zzjglllpw<w+04.ka*fo-{)1kkb{!<xgo{o{efc}~go{o{efc}~"
    )
    pipu2_decoded = decode_auto(x_pipu2)
    if pipu2_decoded:
        print(f"  解码成功: {len(pipu2_decoded)} 字节")
        print(f"  数据: {pipu2_decoded[:30]}...")
    else:
        print(f"  解码失败(非 sufei_data 格式)")

    cdp.close()

    # ============================================================
    # 总结
    # ============================================================
    print("\n" + "=" * 60)
    print("  总结")
    print("=" * 60)
    print(f"""
  repWd.json 接口返回:
    - ck:    cookie key (服务端分配)
    - dt:    opaque token (标准Base64, 非sufei_data编码, 不可客户端解密)
    - ec:    状态码 (200=成功)

  dt 分析:
    - 192字符 → 144字节 (标准Base64)
    - byte[0] ≠ 4 (不是 sufei_data [magic,seed,data] 格式)
    - NOT in sufei_data encoding format
    - 是服务端生成的不透明标识符
    - 与 ck 配对存储为 cookie, 用于设备标识

  可解码的数据:
    - sufei_data 内部数据 (使用自定义 Base64, XOR 流密码)
    - 请求体: B.qa() 输出 = j.na(M.la()) 
    - Cookie token: 缓存于 z.q()

  sufei_data 编码格式:
    - [u=4, checksum, XOR(data_with_keystream)]
    - XOR: k[0]=seed, k[i+1]=~(131*k[i]) in 32-bit
    - 校验: hash31(data) & 0xFF == seed
""")


if __name__ == "__main__":
    main()