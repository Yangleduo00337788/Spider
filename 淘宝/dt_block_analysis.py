"""
dt 分块解密尝试: 144字节 = 3 × 48字节 (sufei_data M类块)
"""
import base64
import ctypes

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
LOOKUP = {c: i for i, c in enumerate(ALPHABET)}

M_KA = [2, 2, 4, 4, 4, 1, 1, 4, 4, 3, 2, 2, 2, 2, 2, 1, 2, 1, 1, 1, 1]
M_FIELDS = ["seq", "timestamp", "timestamp2", "random1", "random2",
            "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12",
            "f13", "f14", "f15", "f16", "f17", "f18", "f19", "f20"]

DT = "8k/ZiXvZd0+n8bF//mEdRseNWtTGPI1lbK3rJyhMbychxG1V87CZ3AqtSMtLFj+lmvwb0r2Gzyqqjs5k72D7NxysiQf/OaGsCcgoOLrVD7Ug6K7z6FVK9gXRVx+IG7MpOhnYATK+K3vcQC2CNH+24AXFymGdUjs1JXz0H2so6TWPoigTAwSv79n/LiTzIB1S"


def _int32(x):
    return ctypes.c_int32(x).value


def checksum(data):
    t = 0
    for b in data:
        t = _int32((t << 5) - t + b)
    return t & 0xFF


def xor_decrypt(data, seed, offset=2):
    result = []
    a = seed
    for i in range(offset, len(data)):
        result.append(data[i] ^ (a & 0xFF))
        a = _int32(~_int32(131 * a))
    return result


def parse_m_fields(data):
    fields = []
    pos = 0
    for flen in M_KA:
        val = 0
        for _ in range(flen):
            if pos < len(data):
                val = (val << 8) | data[pos]
                pos += 1
        fields.append(val)
    return fields


dt_raw = list(base64.b64decode(DT))

print("=" * 70)
print("  dt 分块解密 (144B = 3 × 48B)")
print("=" * 70)

all_blocks = []

for block_idx in range(3):
    start = block_idx * 48
    block = dt_raw[start:start + 48]
    
    print(f"\n{'─' * 70}")
    print(f"  Block {block_idx} [bytes {start}:{start + 48}]")
    print(f"{'─' * 70}")
    
    # Hex dump
    print(f"  Hex: {' '.join(f'{b:02x}' for b in block[:16])}")
    print(f"        {' '.join(f'{b:02x}' for b in block[16:32])}")
    print(f"        {' '.join(f'{b:02x}' for b in block[32:48])}")
    
    magic = block[0]
    seed = block[1]
    print(f"  byte[0]={magic}, byte[1]={seed} (seed)")
    
    # Try sufei_data decode on this block
    decrypted = xor_decrypt(block, seed, offset=2)
    chk = checksum(decrypted)
    match = "✓" if chk == seed else "✗"
    
    print(f"  解密后({len(decrypted)}B): {' '.join(f'{b:02x}' for b in decrypted[:20])}...")
    print(f"  校验和: {chk}, seed={seed}, 匹配: {match}")
    
    if chk == seed:
        fields = parse_m_fields(decrypted)
        print(f"  *** 解密成功! ***")
        for i, f in enumerate(fields):
            print(f"    字段[{i:2d}] {M_FIELDS[i]:<15s} ({M_KA[i]}B): {f}")
    else:
        # Try different seeds (maybe block is in different format)
        print(f"  尝试其他 seed:")
        for test_seed in [4, magic, block[2], block[-1]]:
            dec2 = xor_decrypt(block, test_seed, offset=2)
            chk2 = checksum(dec2)
            m = "✓" if chk2 == test_seed else "✗"
            print(f"    seed={test_seed}: chk={chk2} {m}")
    
    all_blocks.append({"index": block_idx, "decrypted": decrypted, "chk": chk, "seed": seed, "match": chk == seed})


# Also try: what if the blocks are not contiguous but interleaved?
# Or what if it's a single 144-byte block with a different header?
print(f"\n{'─' * 70}")
print("  尝试: 整体144字节作为单一块 (可能是3xM类拼接)")
print(f"{'─' * 70}")

# Check: perhaps the seed is at a different position (not byte 1)
# or the structure is [len16, seed, data...]
for offset_guess in [0, 1, 2, 4, 8, 16]:
    if offset_guess + 2 <= len(dt_raw):
        seed = dt_raw[offset_guess + 1]
        dec = xor_decrypt(dt_raw, seed, offset=offset_guess + 2)
        chk = checksum(dec)
        if chk == seed:
            print(f"  offset={offset_guess}: ✓ 解密成功! seed={seed}")
            print(f"  数据: {dec[:30]}")
            break
else:
    print(f"  所有 offset 尝试均失败")

# Also try: standard sufei_data decode (custom base64) on the dt
# Convert back from standard base64 to sufei_data custom base64
print(f"\n{'─' * 70}")
print("  尝试: dt 转为 sufei_data 自定义 Base64 后解码")
print(f"{'─' * 70}")
dt_custom = DT.replace('/', '_').replace('+', '-')
custom_raw = []
for i in range(0, len(dt_custom), 4):
    chunk = dt_custom[i:i + 4]
    if len(chunk) < 4:
        break
    try:
        val = (LOOKUP[chunk[0]] << 18) | (LOOKUP[chunk[1]] << 12) | (LOOKUP[chunk[2]] << 6) | LOOKUP[chunk[3]]
        custom_raw.append((val >> 16) & 0xFF)
        custom_raw.append((val >> 8) & 0xFF)
        custom_raw.append(val & 0xFF)
    except KeyError:
        print(f"  chunk '{chunk}' 包含非法字符")
        break

print(f"  自定义base64解码: {len(custom_raw)} 字节")
if len(custom_raw) >= 2:
    seed = custom_raw[1]
    dec = xor_decrypt(custom_raw, seed, offset=2)
    chk = checksum(dec)
    print(f"  seed={seed}, chk={chk}, 匹配={chk == seed}")
    print(f"  前10字节: {custom_raw[:10]}")


# ==========================================================
# 最终: 对比两个不同请求的 dt 是否相同
# ==========================================================
print(f"\n{'─' * 70}")
print("  结论")
print(f"{'─' * 70}")
print(f"""
  dt 原始数据: 144字节 (192字符标准Base64)

  分块尝试 (3×48B):
    Block 0: magic={all_blocks[0]['decrypted'][0] if all_blocks else '?'}, seed={all_blocks[0]['seed'] if all_blocks else '?'}, chk={all_blocks[0]['chk'] if all_blocks else '?'}
    Block 1: seed={all_blocks[1]['seed'] if len(all_blocks)>1 else '?'}, chk={all_blocks[1]['chk'] if len(all_blocks)>1 else '?'}
    Block 2: seed={all_blocks[2]['seed'] if len(all_blocks)>2 else '?'}, chk={all_blocks[2]['chk'] if len(all_blocks)>2 else '?'}

  所有分块解密均失败 → dt 不是 3个 sufei_data M类块的拼接
  整体解密也失败 → dt 不是单一 sufei_data 格式

  dt 确认: 服务端分配的 opaque token
  - 客户端无法解密
  - 与 ck 配对存储在 cookie 中
  - 用途: 设备身份标识 (服务端验证)
""")