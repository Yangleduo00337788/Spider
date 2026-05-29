"""
sufei_data v3.8.7 编码/解码器
自定义 Base64 + XOR 流密码 + 校验和

编码结构: [u=4, checksum, XOR_encrypted_data...]
XOR 流密码: k[0]=seed, k[i+1]=~(131*k[i]) in 32-bit, XOR byte = 255 & k[i]
校验和: t=(t<<5)-t+byte, return 255&t
"""

import struct
import ctypes
import base64


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"

LOOKUP = {c: i for i, c in enumerate(ALPHABET)}

HEADER_MAGIC = 4

M_KA = [2, 2, 4, 4, 4, 1, 1, 4, 4, 3, 2, 2, 2, 2, 2, 1, 2, 1, 1, 1, 1]

M_FIELDS = [
    "seq",
    "timestamp",
    "timestamp2",
    "random1",
    "random2",
    "field5",
    "field6",
    "field7",
    "field8",
    "field9",
    "field10",
    "field11",
    "field12",
    "field13",
    "field14",
    "field15",
    "field16",
    "field17",
    "field18",
    "field19",
    "field20",
]


def _int32(x: int) -> int:
    """Convert to signed 32-bit integer (JS semantics)."""
    return ctypes.c_int32(x).value


def _uint32(x: int) -> int:
    """Convert to unsigned 32-bit integer."""
    return x & 0xFFFFFFFF


def checksum(data: bytes | list[int]) -> int:
    """Compute sufei_data checksum over byte array."""
    t = 0
    for b in data:
        t = _int32((t << 5) - t + b)
    return t & 0xFF


def _next_seed(seed: int) -> int:
    """Generate next XOR seed: ~(131 * seed) in 32-bit signed."""
    return _int32(~_int32(131 * seed))


def xor_stream(data: list[int], seed: int, offset: int = 2) -> list[int]:
    """XOR decrypt/encrypt data using sufei_data stream cipher."""
    result = []
    a = seed
    for i in range(offset, len(data)):
        key_byte = a & 0xFF
        result.append(data[i] ^ key_byte)
        a = _next_seed(a)
    return result


def _gen_keystream(seed: int, length: int) -> list[int]:
    """Generate XOR keystream for given seed and length."""
    ks = []
    a = seed
    for _ in range(length):
        ks.append(a & 0xFF)
        a = _next_seed(a)
    return ks


def base64_decode(encoded: str) -> list[int]:
    """Custom base64 decode using sufei_data alphabet."""
    result = []
    for i in range(0, len(encoded), 4):
        chunk = encoded[i:i + 4]
        if len(chunk) < 4:
            break
        val = (
            (LOOKUP[chunk[0]] << 18)
            | (LOOKUP[chunk[1]] << 12)
            | (LOOKUP[chunk[2]] << 6)
            | LOOKUP[chunk[3]]
        )
        result.append((val >> 16) & 0xFF)
        result.append((val >> 8) & 0xFF)
        result.append(val & 0xFF)
    return result


def base64_encode(data: list[int]) -> str:
    """Custom base64 encode using sufei_data alphabet."""
    result = []
    for i in range(0, len(data), 3):
        a = data[i] << 16
        b = (data[i + 1] << 8) if i + 1 < len(data) else 0
        c = data[i + 2] if i + 2 < len(data) else 0
        val = a | b | c
        result.append(ALPHABET[(val >> 18) & 63])
        result.append(ALPHABET[(val >> 12) & 63])
        result.append(ALPHABET[(val >> 6) & 63])
        result.append(ALPHABET[val & 63])
    return "".join(result)


def encode(data: list[int]) -> str:
    """Encode byte array to sufei_data string."""
    chk = checksum(data)
    output = [HEADER_MAGIC, chk]
    keystream = _gen_keystream(chk, len(data))
    for i, b in enumerate(data):
        output.append(b ^ keystream[i])
    return base64_encode(output)


def decode(encoded: str) -> list[int] | None:
    """Decode sufei_data string (custom base64), returns None if checksum fails."""
    raw = base64_decode(encoded)
    if len(raw) < 2:
        return None

    seed = raw[1]
    decrypted = xor_stream(raw, seed, offset=2)

    chk = checksum(decrypted)
    if chk != seed:
        return None

    return decrypted


def decode_standard_base64(encoded: str) -> list[int] | None:
    """Decode using standard base64 + sufei_data XOR/checksum (repWd.json dt format)."""
    try:
        raw = list(base64.b64decode(encoded))
    except Exception:
        return None

    if len(raw) < 2:
        return None

    seed = raw[1]
    decrypted = xor_stream(raw, seed, offset=2)

    chk = checksum(decrypted)
    if chk != seed:
        return None

    return decrypted


def decode_auto(encoded: str) -> list[int] | None:
    """Auto-detect and decode: try standard base64 first, then custom base64."""
    if "/" in encoded or "+" in encoded:
        return decode_standard_base64(encoded)
    return decode(encoded)


def decode_verbose(encoded: str) -> dict:
    """Decode with detailed intermediate steps for debugging."""
    is_standard = "/" in encoded or "+" in encoded

    try:
        raw = list(base64.b64decode(encoded)) if is_standard else base64_decode(encoded)
    except Exception as e:
        return {"encoded": encoded, "error": str(e)}

    seed = raw[1]
    decrypted = xor_stream(raw, seed, offset=2)
    chk = checksum(decrypted)

    return {
        "encoded": encoded,
        "encoded_len": len(encoded),
        "base64_type": "standard" if is_standard else "custom",
        "raw_bytes": len(raw),
        "header": raw[:2],
        "seed": seed,
        "decrypted_len": len(decrypted),
        "decrypted_first_10": decrypted[:10] if len(decrypted) >= 10 else decrypted,
        "checksum": chk,
        "checksum_match": chk == seed,
        "decrypted_full": decrypted if chk == seed else None,
    }


if __name__ == "__main__":
    test_data = list(range(46))

    print("=" * 60)
    print("  sufei_data 解码器测试 - 已知数据验证")
    print("=" * 60)

    encoded = encode(test_data)
    print(f"\n[编码] 输入:  {test_data[:10]}... ({len(test_data)} bytes)")
    print(f"[编码] 输出:  {encoded} ({len(encoded)} chars)")
    print(f"[编码] 预期:  BBcXO1OPX2uzZ9frU3-vmzPHt5tzT_-r0yd3K3NfL_tThxf7Uw9fK_Mn16tTP-8b")
    print(f"[编码] 匹配:  {encoded == 'BBcXO1OPX2uzZ9frU3-vmzPHt5tzT_-r0yd3K3NfL_tThxf7Uw9fK_Mn16tTP-8b'}")

    result = decode_verbose(encoded)
    print(f"\n[解码] 原始字节数: {result['raw_bytes']}")
    print(f"[解码] Header:     {result['header']}")
    print(f"[解码] Seed:       {result['seed']}")
    print(f"[解码] 解密后:     {result['decrypted_first_10']}... ({result['decrypted_len']} bytes)")
    print(f"[解码] 校验和:     {result['checksum']}")
    print(f"[解码] 校验通过:   {result['checksum_match']}")

    decrypted = decode(encoded)
    match = decrypted == test_data
    print(f"\n[验证] 往返加解密: {'PASS' if match else 'FAIL'}")

    if not match and decrypted is not None:
        for i in range(len(test_data)):
            if test_data[i] != decrypted[i]:
                print(f"  位置 {i}: 期望 {test_data[i]}, 实际 {decrypted[i]}")

    # ============================================================
    # 真实 repWd.json dt 解密测试 - 多种方式尝试
    # ============================================================
    print("\n" + "=" * 60)
    print("  repWd.json dt 数据解密分析")
    print("=" * 60)

    real_dt = "8k/ZiXvZd0+n8bF//mEdRseNWtTGPI1lbK3rJyhMbychxG1V87CZ3AqtSMtLFj+lmvwb0r2Gzyqqjs5k72D7NxysiQf/OaGsCcgoOLrVD7Ug6K7z6FVK9gXRVx+IG7MpOhnYATK+K3vcQC2CNH+24AXFymGdUjs1JXz0H2so6TWPoigTAwSv79n/LiTzIB1S"

    # 标准 Base64 解码
    try:
        raw = list(base64.b64decode(real_dt))
    except Exception as e:
        print(f"标准 Base64 解码失败: {e}")
        raw = []

    print(f"\n[分析] dt 长度: {len(real_dt)} 字符 -> {len(raw)} 字节")
    print(f"[分析] 前20字节: {raw[:20]}")
    print(f"[分析] Hex dump:")
    for i in range(0, min(len(raw), 64), 16):
        chunk = raw[i:i + 16]
        hex_str = " ".join(f"{b:02x}" for b in chunk)
        ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"  {i:04x}: {hex_str:<48s} {ascii_str}")

    # 尝试1: sufei_data 标准解码 (byte[1]作为seed)
    print(f"\n[尝试1] sufei_data 标准解码")
    dt_result = decode_verbose(real_dt)
    print(f"  Seed={dt_result['seed']}, Checksum={dt_result['checksum']}, 匹配={dt_result['checksum_match']}")

    # 尝试2: 无header XOR - 从位置0开始，用byte[0]作为seed
    print(f"\n[尝试2] 无header XOR (seed=byte[0]={raw[0]})")
    dec2 = xor_stream(raw, raw[0], offset=0)
    print(f"  前20字节: {dec2[:20]}")

    # 尝试3: 无header XOR - 用固定seed=4
    print(f"\n[尝试3] 无header XOR (seed=4)")
    dec3 = xor_stream(raw, 4, offset=0)
    print(f"  前20字节: {dec3[:20]}")

    # 尝试4: 前2字节可能是一个16-bit长度字段
    if len(raw) >= 2:
        length_hint = (raw[0] << 8) | raw[1]
        print(f"\n[尝试4] 前2字节作为16-bit大端长度: {length_hint}")
        if length_hint <= len(raw) - 2:
            remaining = raw[2:2 + length_hint]
            if len(remaining) >= 2:
                test_seed = remaining[1] if len(remaining) > 1 else 0
                dec4 = xor_stream(remaining, test_seed, offset=2)
                chk4 = checksum(dec4)
                print(f"  剩余数据长度={len(remaining)}, seed={test_seed}, checksum={chk4}, 匹配={chk4 == test_seed}")
                if chk4 == test_seed:
                    print(f"  解密成功! 数据: {dec4[:20]}")

    # 尝试5: 直接用sufei_data XOR keystream (seed=79) 解密全部144字节
    print(f"\n[尝试5] XOR全部144字节 (无header, seed={raw[1]})")
    dec5 = xor_stream(raw, raw[1], offset=0)
    print(f"  前40字节(hex):")
    for i in range(0, min(len(dec5), 48), 16):
        chunk = dec5[i:i + 16]
        hex_str = " ".join(f"{b:02x}" for b in chunk)
        print(f"  {i:04x}: {hex_str}")

    # 尝试6: 跳过前N字节后的sufei_data格式
    for skip in [0, 1, 2, 4, 8]:
        if skip + 2 <= len(raw):
            sub = raw[skip:]
            if sub[1] < 256:
                sub_seed = sub[1]
                sub_dec = xor_stream(sub, sub_seed, offset=2)
                sub_chk = checksum(sub_dec)
                if sub_chk == sub_seed:
                    print(f"\n[尝试6-skip{skip}] 匹配! seed={sub_seed}, 解密长度={len(sub_dec)}")
                    print(f"  数据: {sub_dec[:30]}")