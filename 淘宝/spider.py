import requests


headers = {
    "accept": "*/*",
    "accept-language": "zh-CN,zh;q=0.9",
    "content-type": "text/plain",
    "origin": "https://www.taobao.com",
    "priority": "u=1, i",
    "referer": "https://www.taobao.com/",
    "sec-ch-ua": "\"Chromium\";v=\"148\", \"Google Chrome\";v=\"148\", \"Not/A)Brand\";v=\"99\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\"",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-site",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36"
}
cookies = {
    "t": "7322ba6acfbc1ecb3ae1acddf6959908",
    "thw": "xx",
    "xlly_s": "1",
    "cna": "fJWVIpd6VWYBASQOAzWjOT8j",
    "cookie2": "1bbcb81df1e0bc6cf4a8ef23abc2dd28",
    "_tb_token_": "ee61b3fe8e4b3",
    "mtop_partitioned_detect": "1",
    "_m_h5_tk": "95b8c64b3d89af41c8d36d8ba7979ede_1779957821013",
    "_m_h5_tk_enc": "4b6bf89f25295a96eea6bdc849b59d5c",
    "_samesite_flag_": "true",
    "3PcFlag": "1779949560899",
    "tfstk": "gTRtYFY9pDmgPJlI25DHnIdfWa3nxvYNOh87iijghHKpPUrGhiDwDtKDYtOGsFxLcHTPfrf1mtUvAHpGfsmNcSKhYV5DIFfvMnf13djcjiCvu33nqbck7F5Vh0moZwxL9w1VcjfjK61T1HUEqbck5A_Nieikn5C9bZbuGs61f6NCYawbcnsfR2Qfolwb1nTIJM78CS6fCy_CuZffcn1jJesFks_6csgpRM7jpAmAAPs0MpSXSigu1GNbGBQOCvY1AS_e9NBOVFOTGSwVWOIW5MniVlAcdEWvgrPAfF9y0at_f0XwlpKdWsh3C_Tph3Qe1bqO8dYBrMT8P7T16LdR1dnUL1x9O6O6erNXJ1INdwBQXDIW_eOPO9cSyeOejFRporGf-3jB7C1xN45O1G1d8ImU1ipBhCXNglilQE9pvNC54odkwv27qgQ0C23L3-W18FUrF9Xfj4a5Jg0tM-yVL27dq23L3-W18wIoWqe439uF.",
    "isg": "BFlZd6eEV99HhQtSTMVot34UaEUz5k2YcwtYpnsO1QD-gnkUwzZdaMeUhEb0OuXQ"
}
url = "https://umdcv4.taobao.com/repWd.json"
params = {
    "e": "2072",
    "sv": "199",
    "pv": "234",
    "pn": "www.taobao.com",
    "biz": "0",
    "bx-umidtoken": "T2gAJc4J1_Nrwqt8R1JngQD43mjDWKPe2FdpHPhBPLAwJM-VYwjfJZCFwzyBZS5EG04=",
    "tid": "O8G627T_DpneduyRJSxNP1ZJbKw9gQzre0S3h6Km32w=",
    "tk": "iZngiiIbLPRqOycD\\u0021gMYhTouDT8ldby8VkhnbBA==",
    "x-pipu2": "{nbuj`zzjglllpw<w+04.ka*fo-{)1kkb{\\u0021<xgo{o{efc}~go{o{efc}~",
    "bx-ua": "234\\u0021t 4eKxJjeeP4ddNJGTBeIuMItRRzqIvLlMR3NNdTZDF2xgbvQrDQH43dpbQ0IFzGbG Q3PLsyeP5uRCONPLMuv8sMC30HfnU6PWwLZoZQppvc25TaY JrmJ3PcCdLpQ93iTwrnZZQkp/cs4Tn3o6QQyNg4 0OVmd9iMYhIoZQppvGplrBIoyQCyNhsf Z3UT37JThLZZQks/c24HVIodOQ4DGxr4Z3wTd1JThSLZfks/gsdHjPWKQQymCre jLUH9AdHPnoZQppQl2U2evjJvQVDhxkZn3UH3sV7CI6eQpsvcse7n3oHKzwFuWMZhpUH9AdThn0 2j3duL67nMWHQCymNr Zn3wHH1cDG89 w4r4geY96RwHQQVmhsWZZ3UxM1J6vj8BwdcFaSU1a jHQQVNhxtZZ3wd9iJTfeI7ukeRyZuagnECUP4 EwnpkTy VEmMJFv8PTwxiJvft8rGaSmEYdrg0y5siEhS/TJjkbRtOn52K0UnPpyM/IvOheVnS3W9 ZkXUdBj7il1KqbNUVVez0Zt jVXrWj1mBaXBjkyun6CQxxPPLOhEU5iZcypi1HsK1hMWr/L8R EO6L4DkDtONoHLl9Cgwb7G4Cz4vuKTrmoubywMrPhRuv NjzbFNNrwN81RHWUOdEVkCQ4Se0Ogcu7BKHpwgH9hGmjqYUqpIq45bSCf tCemcSuiq5fmm7/w9EQ83gcyAnKZjgJuuVn3veXc7NCv24ZMCgQb17oyZQD4VPx/p17uWSfnueuHocNiD8AAt2pdhghTmYbUCmXL4OrmFMm9HqZGqS/QaLhPVycRLmy65VzkOr/uC4btcXkQa47Wf/EZwgVk/QJ0pDzIIVFqFgH7vFLRYQbEZ6NDbj6hZBkqaZK9rXLQO6cnDSa5v5pLJ3q 9SRrG0RlgKnSkRcKY9edOqrva9luKtzfAYcSK0a6dhm9goFBc4leVqA2F6q4SL3YubbqdbWKJQQboNXKg1ybQU1WbZEnxR0wAZqPXAap0xwAUywqn79DmU45YacbJyqyhiOQdwsJXxvc951BBYK91y4KfHnQ71XdZ06LQopyeHta/vqmlrLMbdIwg4TUZ/aRwrnT5xPSt7TiaZ5S5dRfOHUalvK8B6Gii0lbabbGh 9FWUjQqNJa8e 72CuKVP5pdr8csKV3ZyIGQQTCkXVWcBpRy033uWD6O8QNsnEFL61oLc5dZ5SMVzJK22X5Zf0cw UdLtmsMks4lppxQrB10cCfHLtCwZ Vugk03kV5N7m6pZPkVw8IIT2jJqXtRSLuzPU3j9J3M1YLtkAIdagNJxKz6PfQNZe5OuMhM3XOzGpbvtWka6mWHq65/65Cqt7GqcvqiBIijF67Rb9YHrewe7ZS3KJP9xEbMgyElFLvs7oMy/vaafgN5IKh9UFSaN8/tgJmEwhPn2oHl1w7zNjAONRNrI17QZ2nkrQJ7lb4j4BWe0/3fF9o/vbdcGKFcG8W0wFwXU3ASiIckoIssN6v7kJmsVZ8MRXyNcWWIAaPM1IfBzdXaaoEW2DLZ2pHwyXcB77vAA1OLCry/WLKsE7i4AnNaen9eQYb24s0DQxdvYnt66OswveQ/8XgFBvTkq8TrPeLaYG67RorMEcecliqgHIm9GDjwV0y6m2X9c3K/s85NLza4="
}
data = {
    "t1KbO6jrOTzVFOj9F/CvXcWBOy9m8lmSOZWvEsafapEot+z44T5B1ASy0EwGol1dAL02Iae4VAG1M1TWmHK/ag9/Slm+hjXYdclv3DPnfjb3X+W1pduPG8u8+JapvE2AmIu52g1hkqXxO+CLRAWkkSkcFLScMnDiQkU5aaW87nRcVRVLOA835UWUvJWSao5cUFP7UvfCwGPQOJbxY7L3FonnZ2Np9DmPDifYCKACII1ilYongkcbnwguGAdxtIYnGbgu7/t417RJklvnjPimZnw7vkyMsocIUsE3XHiEAqLWtxA4iTEyNOKnFvVtnwwV5pSchVtZhPgWKenE+8RoV+9szDt8sLM9WJEeeb4LyNmJD0eY2Nu94mn431wegndXD+IlrhEwM+QKNX1C2eqO9huYYOFymliwxA3VZipI8gWu5ay514xl0INPy+Q4lWBL16AwMDoUUnopMc3FjQGCiRLO6B1Ozbh1mCxL3OsbGJOMRNgc0GGXOalxrVS1J6ILekBe781bePNSM/k08IoqnuDgMSfepAd5J1DqEHflM/S6BkzCq+XKbYfZsPNSSpEWWWMjktWRE9JfTpRD1lg1JIjY1bm6FtELXsbn9EcS2dkktFnsEqcLzXNE7IkwHZ9SSAuaIuSadNdhBO8SYgL2gV1SqYrPJ24dS/hetWb0aSJZ1ry+srzYerwpC5HlDkRMERR4Za5ze1CmERJUg1xjodtGg5S/8mlXkKf1fLArt+htqIxDNbPovUD7DNy6iTOcl/69B9q6oCKR8DDEZTbZKR4TbBUfvNidV9u7rSCU5w7sO2DY/76dVYabgOn7a+/jJwTA02yoGyO08ZhkM0nLQQvCIng/pPQHSiSomMofcEvj8XQygVXhE2/GYXF9M0cwDGC4Fq3Q6IJQtxtftDl5O/JO+r8t8N9p7r7C12sKZseByZTqB1s2Q/v3FkcP8aoEFuhdPFBK54v8+admK4z3SZ/d65Wuh1v7/hoBg0lNoN50o9FMAKBX5A4SqQvu4+G2n9p+IMzULCesZxnh/+oMr3RdtfH6WT+XfvzxXpcZZEZuDW1Ay9+rqF1bqz5qFqr9vzeO7uT0ebfFNkKu2WXtiQDHmR8Vr57V8IEHUnRR/wTuVqG0bYQI95OV71X6pCMFL7uRWIlBWMZ4M3Hb9qvcRK5M35KeviVYtlU1D5HEK/062cvLIaFwbvTdRHKRs8UZcKdMAXYIWBTA6TiBMiYN2tAOnJS/4WAy+zv4KDgfnw5w1efikj2CYgDEMv5xTHtW7acv+ReaICfER2NNx35vKnsUuoAHwklAs0y50jBMtwe2xhTRIC228Q3kSobjPbgTrGzWL0sA90yjUjWGK2/KFMHM9SGJWrpeRbwVJA61+jaHadoc9HEZeRIVZ5qmYmZLDYNzMVMSrS4H/6nyKbQg2hlaGXAw+R8k7dIOb/HuqV7VqNv+4YxUTdogALnzig+WXvKISRNt97+3TiJFJvEM9O1OtuTnwKqDfHcnI5nZJB0obRDr7V/PfjFfiIpJPN/VLxSu9XagGufIqppifpe8FF30A4FbS+hX02ntXT8xwvamo/Ez6zMxnt5BcPnXE+RO8IXcDjpWiZq/poS+Dm/WhQ": "="
}
response = requests.post(url, headers=headers, cookies=cookies, params=params, data=data)

print(response.text)
print(response)