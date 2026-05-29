"""
repWd.json 请求数据深度分析脚本
分析 x-pipu2, bx-ua, post_data 的混淆/加密方式
"""
import base64
import itertools


# ============================================================
# 原始数据
# ============================================================

X_PIPU2 = (
    "{nbuj`zzjglllpw<w+04.ka*fo-{)1kkb{!<xgo{o{efc}~go{o{efc}~"
)

BX_UA = (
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

POST_DATA = (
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

RESPONSE_DT = (
    "8k/ZiXvZd0+n8bF//mEdRseNWtTGPI1lbK3rJyhMbychxG1V87CZ3AqtSMtLFj+lmvwb0r2Gzyqqjs5k72D7NxysiQf/OaGsCcgoOLrVD7Ug6K7z6FVK9gXRVx+IG7MpOhnYATK+K3vcQC2CNH+24AXFymGdUjs1JXz0H2so6TWPoigTAwSv79n/LiTzIB1S"
)


# ============================================================
# 分析 x-pipu2 (XOR 混淆?)
# ============================================================

def xor_bytes(data: bytes, key: int) -> bytes:
    return bytes(b ^ key for b in data)


def is_printable_ratio(s: str, threshold=0.8) -> bool:
    if not s:
        return False
    printable = sum(1 for c in s if 32 <= ord(c) < 127 or c in "\n\r\t")
    return printable / len(s) >= threshold


def crack_xor(data: str):
    """暴力破解单字节XOR, 寻找可读文本"""
    raw = data.encode("latin-1")
    candidates = []
    for key in range(256):
        decoded = xor_bytes(raw, key)
        try:
            text = decoded.decode("latin-1")
        except Exception:
            continue
        if is_printable_ratio(text, 0.7):
            candidates.append((key, text))
    return candidates


def crack_multi_xor(data: str):
    """尝试多字节重复XOR (2/3/4字节key)"""
    raw = data.encode("latin-1")
    results = []
    for key_len in [2, 3, 4, 5, 8]:
        best_keys = []
        for pos in range(key_len):
            chunk = raw[pos::key_len]
            best = None
            best_score = 0
            for k in range(256):
                decoded = bytes(b ^ k for b in chunk)
                try:
                    text = decoded.decode("latin-1")
                except Exception:
                    continue
                score = sum(1 for c in text if c.isalnum() or c in " ./_-:")
                if score > best_score:
                    best_score = score
                    best = k
            best_keys.append(best)

        # Apply with best keys
        result = bytes(raw[i] ^ best_keys[i % key_len] for i in range(len(raw)))
        try:
            text = result.decode("latin-1")
        except Exception:
            text = str(result)
        results.append((key_len, best_keys, text))
    return results


# ============================================================
# 分析 post_data
# ============================================================

def analyze_post_data(data: str):
    """分析请求体结构"""
    raw = base64.b64decode(data)
    print(f"  post_data 解码: {len(raw)} 字节")
    print(f"  Hex dump (前256字节):")
    for i in range(0, min(len(raw), 256), 32):
        chunk = raw[i:i + 32]
        hex_str = " ".join(f"{b:02x}" for b in chunk)
        ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"    {i:04x}: {hex_str}")
        print(f"          {ascii_str}")

    # 检查是否有重复模式
    print(f"\n  重复模式检测:")
    for block_size in [8, 16, 32]:
        blocks = {}
        for i in range(0, len(raw) - block_size, block_size):
            block = raw[i:i + block_size]
            blocks[block] = blocks.get(block, 0) + 1
        dupes = {k: v for k, v in blocks.items() if v > 1}
        if dupes:
            print(f"    块大小={block_size}: {len(dupes)} 个重复块")

    # 检查是否包含 sufei_data 编码块
    # sufei_data 编码以 base64 编码的 [4, checksum, ...] 开始
    # 对应自定义base64: 第0个字符='B'(当byte[0]=4), 'A'(当byte[0]=0)
    print(f"\n  sufei_data 标记检测:")
    text_raw = data  # base64 string
    for i in range(0, min(len(text_raw), 500), 64):
        chunk = text_raw[i:i + 64]
        print(f"    offset={i:4d}: {chunk}")

    return raw


# ============================================================
# 主逻辑
# ============================================================

print("=" * 70)
print("  repWd.json 请求数据深度分析")
print("=" * 70)

# --- x-pipu2 ---
print(f"\n{'─' * 70}")
print("  [x-pipu2] XOR 暴力破解")
print(f"{'─' * 70}")
print(f"  原始值: {X_PIPU2}")
print(f"  长度: {len(X_PIPU2)} 字符")

candidates = crack_xor(X_PIPU2)
if candidates:
    print(f"\n  找到 {len(candidates)} 个可能的单字节XOR解密:")
    for key, text in candidates:
        print(f"    key=0x{key:02x} ({key:3d}): {text[:80]}")
else:
    print(f"  单字节XOR未找到可读结果")

print(f"\n  多字节XOR尝试:")
multi_results = crack_multi_xor(X_PIPU2)
for key_len, keys, text in multi_results:
    keys_hex = ",".join(f"0x{k:02x}" for k in keys)
    print(f"    key_len={key_len}, keys=[{keys_hex}]: {text[:80]}")

# 尝试反向：x-pipu2 可能是 s.slice(0, 48) 之类的JS代码片段
# 检查字符频率是否匹配常见JS关键字
print(f"\n  字符分布分析:")
freq = {}
for c in X_PIPU2:
    freq[c] = freq.get(c, 0) + 1
sorted_freq = sorted(freq.items(), key=lambda x: -x[1])[:15]
print(f"  最高频字符: {[(c, n) for c, n in sorted_freq]}")

# --- bx-ua ---
print(f"\n{'─' * 70}")
print("  [bx-ua] 分析")
print(f"{'─' * 70}")
print(f"  长度: {len(BX_UA)} 字符")
print(f"  末尾为 '=' → 标准 Base64")
try:
    bx_raw = base64.b64decode(BX_UA)
    print(f"  解码: {len(bx_raw)} 字节")
    print(f"  前64字节 hex:")
    for i in range(0, min(len(bx_raw), 128), 32):
        chunk = bx_raw[i:i + 32]
        hex_str = " ".join(f"{b:02x}" for b in chunk)
        print(f"    {i:04x}: {hex_str}")
except Exception as e:
    print(f"  解码失败: {e}")

# --- post_data ---
print(f"\n{'─' * 70}")
print("  [post_data] 请求体分析")
print(f"{'─' * 70}")
post_raw = analyze_post_data(POST_DATA)

# 检查 post_data 是否为分段加密（每32字节一块?）
print(f"\n  尝试分块XOR解密 (块大小=16, seed递增):")
try:
    raw = post_raw
    for seed_start in [4, 79, 242]:
        result = []
        a = seed_start
        for i in range(min(256, len(raw))):
            result.append(raw[i] ^ (a & 0xFF))
            a = (~(131 * a)) & 0xFFFFFFFF  # sufei_data XOR algorithm
        text = bytes(result)
        ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in text[:128])
        print(f"    seed={seed_start}: {text[:48].hex(' ')}")
        print(f"    ASCII: {ascii_str[:80]}")
except Exception as e:
    print(f"    失败: {e}")

# --- response dt ---
print(f"\n{'─' * 70}")
print("  [response dt] 对比分析")
print(f"{'─' * 70}")
dt_raw = base64.b64decode(RESPONSE_DT)
print(f"  dt 长度: {len(dt_raw)} 字节")
print(f"  post_data 长度: {len(post_raw)} 字节")
print(f"  比例: {len(post_raw) / len(dt_raw):.1f}x (请求体是dt的 {len(post_raw) / len(dt_raw):.1f} 倍)")

# post_data 可能是 多个 46字节块 (sufei_data M类) 的拼接
print(f"\n  post_data / 46字节(M类) = {len(post_raw) / 46:.1f} 块")
print(f"  post_data / 48字节(M类+header) = {len(post_raw) / 48:.1f} 块")
print(f"  dt / 46字节 = {len(dt_raw) / 46:.1f} 块")
print(f"  dt / 48字节 = {len(dt_raw) / 48:.1f} 块")

# ============================================================
print(f"\n{'=' * 70}")
print("  总结")
print(f"{'=' * 70}")
print(f"""
  x-pipu2 ({len(X_PIPU2)}B): 非标准base64, 可能是单字节XOR混淆的文本
  bx-ua   ({len(BX_UA)}B): 标准base64解码 → {len(bx_raw)}字节二进制
  post_data ({len(POST_DATA)}B): 标准base64解码 → {len(post_raw)}字节
  dt       ({len(RESPONSE_DT)}B): 标准base64解码 → {len(dt_raw)}字节
  
  关键比例:
    dt:         144B = 3  × 48B (恰好3个 sufei_data M类+header块)
    post_data:  1216B = 25.3 × 48B (不是整数倍数, 但 1216/64=19)
    
  dt 可能是加密后的设备指纹(144字节=3个M类数据块)
  但仍无法用 sufei_data XOR 解密，可能是 AES 或服务端专属密钥加密
""")