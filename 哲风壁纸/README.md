# 哲风壁纸 (haowallpaper.com) 爬虫 & 画廊

> haowallpaper.com 是一个壁纸网站，其 API 请求参数使用 AES-128-CBC 加密。本项目完整记录了从逆向分析到动态加解密的全过程，并提供 Python 爬虫 + HTML 画廊页面。

---

## 一、项目结构

```
网站/
├── main.py          # Python 爬虫（AES 动态加解密）
├── gallery.html     # 纯前端画廊页面（CryptoJS 加解密，支持翻页/搜索/下载）
├── test_url2.py     # 原图 URL 探测脚本（临时）
├── test_url3.py     # 原图 URL 探测脚本（临时）
├── requirements.txt # Python 依赖
└── README.md        # 本文件
```

---

## 二、加密方案分析（完整逆向过程）

### 2.1 发现问题

访问 haowallpaper.com，打开 Chrome DevTools → Network 面板，翻页时发现 API 请求：

```
GET https://haowallpaper.com/link/pc/wallpaper/wallpaperList?data=xxx...
```

其中 `data` 参数是一长串 Base64 字符串，显然不是明文。

### 2.2 定位加密代码

使用 JSReverser-MCP（Chrome DevTools Protocol + 逆向工具链）连接调试浏览器：

1. **启动调试 Chrome**：
   ```bash
   chrome.exe --remote-debugging-port=9222 --user-data-dir="C:\chrome-debug-profile"
   ```

2. **用 MCP 工具采集 JS 代码** → 找到主 bundle 文件 `BO0j2G6G.js`

3. **关键代码定位**：在 `BO0j2G6G.js` 中搜索 `encrypt` / `decrypt` / `AES`，定位到请求拦截器代码：

   ```javascript
   // 请求加密：拦截所有 API 请求，将 params.data 替换为加密后的密文
   const key = CryptoJS.enc.Utf8.parse("68zhehao2O776519");
   const iv = CryptoJS.enc.Utf8.parse("aa176b7519e84710");

   // 响应解密：拦截所有 API 响应，将 data 字段解密还原
   ```

4. **通过 MCP Hook 验证**：在浏览器中 Hook `CryptoJS.AES.encrypt` 函数，输入输出对比确认加密参数。

### 2.3 加密方案详情

| 项目 | 值 |
|------|-----|
| **算法** | AES-128-CBC |
| **密钥 (Key)** | `68zhehao2O776519`（16字节） |
| **初始向量 (IV)** | `aa176b7519e84710`（16字节） |
| **填充模式** | PKCS7 (Pkcs7) |
| **输出编码** | Base64 |
| **加密流程** | `JSON明文` → `AES-CBC(PKCS7)` → `Base64` → `URL参数` |
| **解密流程** | `Base64` → `AES-CBC解密` → `去尾部\x00` → `JSON明文` |

### 2.4 数据流图

```
┌─────────────────────────────────────────────────────────────────┐
│                        前端 (Nuxt.js)                            │
│                                                                  │
│  请求参数对象          加密后的 Base64           HTTP GET        │
│  {page:1, rows:12,  ──▶ AES-128-CBC ──▶ ?data=xxxxx ──▶  API   │
│   search:"风景",      PKCS7 padding                             │
│   sortType:3, ...}                                              │
│                                                                  │
│  JSON 明文对象         解密后的 UTF-8           HTTP Response    │
│  {list:[...],       ◀── AES-128-CBC ◀── {status:200,  ◀── API  │
│   pages:3098,           去尾部\x00         data:"yyyyy"}         │
│   total:37165}                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 三、Python 爬虫使用

### 3.1 安装依赖

```bash
pip install -r requirements.txt
```

`requirements.txt` 内容：
```
requests>=2.31.0
urllib3>=2.0.0
pycryptodome>=3.20.0
```

### 3.2 核心代码

```python
from base64 import b64encode, b64decode
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

AES_KEY = b"68zhehao2O776519"
AES_IV = b"aa176b7519e84710"

def aes_encrypt(plaintext: str) -> str:
    """将 JSON 字符串加密为 Base64"""
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    encrypted = cipher.encrypt(pad(plaintext.encode("utf-8"), AES.block_size))
    return b64encode(encrypted).decode()

def aes_decrypt(ciphertext_b64: str) -> str:
    """将 Base64 密文解密为 JSON 字符串"""
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    raw = b64decode(ciphertext_b64)
    decrypted = unpad(cipher.decrypt(raw), AES.block_size)
    return decrypted.decode("utf-8").rstrip("\x00")
```

### 3.3 API 调用示例

```python
import json, requests

params_json = json.dumps({
    "page": 1,
    "rows": 12,
    "search": "风景",
    "sortType": 3,
    "wpType": "1,3,4",
}, separators=(",", ":"))

encrypted = aes_encrypt(params_json)

resp = requests.get(
    "https://haowallpaper.com/link/pc/wallpaper/wallpaperList",
    params={"data": encrypted},
    headers={
        "token": "ack:xxx",
        "referer": "https://haowallpaper.com/",
        "accept": "application/json",
    },
    verify=False,
)

result = resp.json()
decrypted_data = aes_decrypt(result["data"])  # 解密响应
wallpapers = json.loads(decrypted_data)["list"]
```

### 3.4 API 返回字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `wtId` | string | 壁纸唯一 ID |
| `fileId` | string | 文件 ID（用于图片 URL） |
| `type` | int | 类型：1=静态图，3=动漫，4=其他 |
| `fileMb` | string | 文件大小（如 "28.85 MB"） |
| `rw` | string | 原图宽度（px） |
| `rh` | string | 原图高度（px） |
| `labelList` | string[] | 标签列表 |
| `downCount` | string | 下载次数 |
| `favorCount` | string | 收藏次数 |
| `pages` | int | 总页数 |
| `total` | int | 总壁纸数 (~37,165) |

### 3.5 图片端点

| 端点 | 用途 | 画质 |
|------|------|------|
| `/link/common/file/getCroppingImg/{fileId}` | 缩略图 | ~30KB（模糊） |
| `/link/common/file/previewFileImg/{fileId}` | 预览图 | ~80KB（较清晰）⭐ |
| `/link/common/file/getCompleteUrl/{wtId}` | 原图下载链接 | 需登录（error 3004） |

> **注意**：原图（28MB+）需要通过 `getCompleteUrl` 端点获取真实下载 URL，但该端点需要登录态。未登录状态下，`previewFileImg` 是最佳选择。

### 3.6 请求头说明

```python
headers = {
    "token": "ack:_17799410094655420592100275",  # 必须，匿名 token
    "referer": "https://haowallpaper.com/",       # 必须，防盗链
    "accept": "application/json",
}
cookies = {
    "askId": "ack:_17799410094655420592100275",   # 与 token 相同
    "server_name_session": "9cdac79338...",        # 会话 ID
}
```

---

## 四、HTML 画廊页面

`gallery.html` 是一个纯前端页面，无需后端服务器，直接用浏览器打开即可：

- **AES 加解密**：使用 CryptoJS 库在前端完成
- **翻页**：支持上下翻页，只显示底部页码
- **搜索**：支持关键词搜索壁纸
- **下载**：点击卡片右上角下载按钮即可下载预览图

### 使用方式

1. 直接双击 `gallery.html` 用浏览器打开
2. 在搜索框输入关键词（如"风景"、"动漫"、"猫咪"）
3. 点击翻页浏览
4. 鼠标悬停卡片 → 点击 ⬇ 按钮下载

---

## 五、逆向工具链总结

### 用到的工具

| 工具 | 用途 |
|------|------|
| **Chrome DevTools Protocol** | 远程调试浏览器 |
| **JSReverser-MCP** | 自动化 JS 逆向（代码采集、Hook 注入、调用栈追踪） |
| **Python + pycryptodome** | 复现加解密逻辑 |

### 逆向步骤

1. 启动调试 Chrome：`chrome.exe --remote-debugging-port=9222`
2. 用 MCP 采集页面 JS 代码（`collect_code` full mode）
3. 分析 bundle 文件，搜索 `encrypt`/`AES`/`CryptoJS` 关键字
4. Hook `CryptoJS.AES.encrypt` 验证加解密参数
5. 提取 Key、IV、Mode、Padding 参数
6. 用 Python/pycryptodome 复现

### 关键发现

- **Key 硬编码在前端 JS 中**：`"68zhehao2O776519"` — 前端加密的本质是"防君子不防小人"
- **所有 API 请求/响应都加密**：拦截器统一处理，不是逐个接口单独加密
- **Nuxt.js 框架**：bundle 文件名 `BO0j2G6G.js`，Webpack 打包产物
- **解密后需去尾部空字符**：`\x00` padding 残留需要 `.rstrip("\x00")` 处理

---

## 六、注意事项

1. **SSL 证书**：haowallpaper.com 使用自签名证书，需 `verify=False` + `urllib3.disable_warnings()`
2. **Token 有效期**：匿名 token 可能会过期，需从浏览器重新获取
3. **原图下载**：当前只能获取 ~80KB 预览图，28MB+ 原图需要登录账号
4. **请求频率**：建议控制请求频率，避免触发反爬机制