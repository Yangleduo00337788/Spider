import json
import urllib3
import requests
from base64 import b64encode, b64decode
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

AES_KEY = b"68zhehao2O776519"
AES_IV = b"aa176b7519e84710"
API_URL = "https://haowallpaper.com/link/pc/wallpaper/wallpaperList"


def aes_encrypt(plaintext: str) -> str:
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    encrypted = cipher.encrypt(pad(plaintext.encode("utf-8"), AES.block_size))
    return b64encode(encrypted).decode()


def aes_decrypt(ciphertext_b64: str) -> str:
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    raw = b64decode(ciphertext_b64)
    decrypted = unpad(cipher.decrypt(raw), AES.block_size)
    return decrypted.decode("utf-8").rstrip("\x00")


def build_headers(token: str, referer: str) -> dict:
    return {
        "accept": "application/json",
        "accept-language": "zh-CN,zh;q=0.9",
        "cache-control": "no-cache",
        "referer": referer,
        "token": token,
        "user-agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36"
        ),
        "sec-ch-ua": '"Chromium";v="148", "Google Chrome";v="148", "Not/A)Brand";v="99"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
    }


def fetch_wallpaper_list(
    page: int = 1,
    rows: int = 12,
    search: str = "",
    type_id: str = "",
    ratio_id: str = "",
    ratio_val: str = "",
    color_id: str = "",
    lb_name: str = "",
    sort_type: int | None = None,
    wp_type: str | None = None,
    img_search: str = "",
    is_favorites: bool = False,
    token: str = "",
    session: str = "",
    referer: str = "",
) -> dict:
    params = {
        "page": page,
        "rows": rows,
        "search": search,
        "typeId": type_id,
        "ratioId": ratio_id,
        "ratioVal": ratio_val,
        "colorId": color_id,
        "lbName": lb_name,
        "sortType": sort_type,
        "wpType": wp_type,
        "imgSearch": img_search,
        "isFavorites": is_favorites,
    }

    params_json = json.dumps(params, separators=(",", ":"))
    encrypted_data = aes_encrypt(params_json)
    headers = build_headers(token, referer)

    cookies = {"askId": token, "server_name_session": session}

    response = requests.get(
        API_URL,
        headers=headers,
        cookies=cookies,
        params={"data": encrypted_data},
        verify=False,
        timeout=30,
    )
    response.raise_for_status()
    result = response.json()

    if result.get("status") != 200:
        raise RuntimeError(f"API 返回异常: {result}")

    if result.get("data"):
        decrypted = aes_decrypt(result["data"])
        result["data"] = json.loads(decrypted)

    return result


if __name__ == "__main__":
    result = fetch_wallpaper_list(
        page=1,
        token="ack:_17799410094655420592100275",
        session="9cdac79338f9dee0387a1ad8bf67ce70",
        referer="https://haowallpaper.com/",
        wp_type="1,3,4",
        sort_type=3,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))