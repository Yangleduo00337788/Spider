import requests
import json


headers = {
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Connection": "keep-alive",
    "Content-Type": "application/json",
    "Lts-Sdk-Request-Id": "dde46af4f1a54bc69d1766b1aa10d715",
    "Lts-Sdk-Version": "1.0.15",
    "Origin": "https://blog.csdn.net",
    "Referer": "https://blog.csdn.net/nav/back-end",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-site",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
    "X-Sdk-date": "20260529T113227Z",
    "sec-ch-ua": "\"Chromium\";v=\"148\", \"Google Chrome\";v=\"148\", \"Not/A)Brand\";v=\"99\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
url = "https://eva2.csdn.net/v3/06981375190026432f77c01bfca33e32/lts/groups/dadde766-b087-42da-8e67-d2499a520ee7/streams/ea448b34-0491-4546-87aa-059120b54c53/logs"
data = {
    "labels": {},
    "logs": [
        {
            "contents": [
                {
                    "pid": "blog",
                    "ref": "https://blog.csdn.net/?spm=1000.2115.3001.4477",
                    "curl": "https://blog.csdn.net/nav/back-end",
                    "dest": "",
                    "spm": "1001.2100.3001.10568",
                    "extra": "{\"version\":\"new\",\"index\":13,\"navType\":\"\"}",
                    "t": "1780054345",
                    "eleTop": "2091",
                    "cCookie": "c_ab_test=1;c_session_id=10_1780054248812.664669;c_first_ref=www.baidu.com;c_first_page=https%3A//www.csdn.net/;c_dsid=11_1780054248233.279113;c_segment=15;c_bot_session=1780054249ee42a0c09e4bdc24;c_sid=7210a52bad596b8cb321916fbe7708ba;c_bot_token=1001780054249ee42a0c09e4bdc24d7c7f3;c_bot_rules=-;c_bot_score=100;c_bot_fp=e58771ff07327ed9331e9d3e55e2966d;c_pref=https%3A//www.csdn.net/;c_ref=https%3A//blog.csdn.net/%3Fspm%3D1000.2115.3001.4477;c_page_id=default;c_tos=tfsqpv;",
                    "__time__": 1780054345,
                    "urn": "1780054345321-9eeceb6b-73c2-4b73-9916-1a302fe67dd6",
                    "pv_urn": "1780054339024-f20e988f-83bf-4bc3-9683-ab63ec28daf9",
                    "hca": "D0D984181634D4BE",
                    "log_id": "268",
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
                    "cid": "10_7106187130-1778741186254-512959",
                    "uid": "",
                    "sid": "10_1780054248812.664669",
                    "dc_sid": "7210a52bad596b8cb321916fbe7708ba",
                    "did": "10_7106187130-1778741186254-512959",
                    "utm": "",
                    "platform": "PC",
                    "fid": "20_10254788818-1778741184815-813839",
                    "__client_time__": 1780054345323
                }
            ]
        },
        {
            "contents": [
                {
                    "pid": "blog",
                    "ref": "https://blog.csdn.net/?spm=1000.2115.3001.4477",
                    "curl": "https://blog.csdn.net/nav/back-end",
                    "dest": "https://blog.csdn.net/htw250056/article/details/161023320",
                    "spm": "1001.2100.3001.7377",
                    "extra": "{\"version\":\"new\",\"index\":14,\"navType\":\"\"}",
                    "mod": "",
                    "dist_request_id": "1780054339803_00465",
                    "ab_strategy": "default",
                    "index": "13",
                    "style": "PIC_V2_11",
                    "strategy": "classify_tag",
                    "t": "1780054345",
                    "eleTop": "2145",
                    "cCookie": "c_ab_test=1;c_session_id=10_1780054248812.664669;c_first_ref=www.baidu.com;c_first_page=https%3A//www.csdn.net/;c_dsid=11_1780054248233.279113;c_segment=15;c_bot_session=1780054249ee42a0c09e4bdc24;c_sid=7210a52bad596b8cb321916fbe7708ba;c_bot_token=1001780054249ee42a0c09e4bdc24d7c7f3;c_bot_rules=-;c_bot_score=100;c_bot_fp=e58771ff07327ed9331e9d3e55e2966d;c_pref=https%3A//www.csdn.net/;c_ref=https%3A//blog.csdn.net/%3Fspm%3D1000.2115.3001.4477;c_page_id=default;c_tos=tfsqpv;",
                    "__time__": 1780054345,
                    "urn": "1780054345323-706d47c0-d71a-4489-abe6-89913f1c9053",
                    "pv_urn": "1780054339024-f20e988f-83bf-4bc3-9683-ab63ec28daf9",
                    "hca": "D0D984181634D4BE",
                    "log_id": "269",
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
                    "cid": "10_7106187130-1778741186254-512959",
                    "uid": "",
                    "sid": "10_1780054248812.664669",
                    "dc_sid": "7210a52bad596b8cb321916fbe7708ba",
                    "did": "10_7106187130-1778741186254-512959",
                    "utm": "",
                    "platform": "PC",
                    "fid": "20_10254788818-1778741184815-813839",
                    "__client_time__": 1780054345324
                }
            ]
        },
        {
            "contents": [
                {
                    "pid": "blog",
                    "ref": "https://blog.csdn.net/?spm=1000.2115.3001.4477",
                    "curl": "https://blog.csdn.net/nav/back-end",
                    "dest": "https://blog.csdn.net/htw250056/article/details/161023320",
                    "spm": "1001.2100.3001.7377",
                    "extra": "{\"version\":\"new\",\"index\":14,\"navType\":\"\"}",
                    "mod": "",
                    "dist_request_id": "1780054339803_00465",
                    "ab_strategy": "default",
                    "index": "13",
                    "style": "PIC_V2_11",
                    "strategy": "classify_tag",
                    "t": "1780054345",
                    "eleTop": "2173",
                    "cCookie": "c_ab_test=1;c_session_id=10_1780054248812.664669;c_first_ref=www.baidu.com;c_first_page=https%3A//www.csdn.net/;c_dsid=11_1780054248233.279113;c_segment=15;c_bot_session=1780054249ee42a0c09e4bdc24;c_sid=7210a52bad596b8cb321916fbe7708ba;c_bot_token=1001780054249ee42a0c09e4bdc24d7c7f3;c_bot_rules=-;c_bot_score=100;c_bot_fp=e58771ff07327ed9331e9d3e55e2966d;c_pref=https%3A//www.csdn.net/;c_ref=https%3A//blog.csdn.net/%3Fspm%3D1000.2115.3001.4477;c_page_id=default;c_tos=tfsqpv;",
                    "__time__": 1780054345,
                    "urn": "1780054345325-318aad21-aabb-4e33-aeaa-40cc5adc2d76",
                    "pv_urn": "1780054339024-f20e988f-83bf-4bc3-9683-ab63ec28daf9",
                    "hca": "D0D984181634D4BE",
                    "log_id": "270",
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
                    "cid": "10_7106187130-1778741186254-512959",
                    "uid": "",
                    "sid": "10_1780054248812.664669",
                    "dc_sid": "7210a52bad596b8cb321916fbe7708ba",
                    "did": "10_7106187130-1778741186254-512959",
                    "utm": "",
                    "platform": "PC",
                    "fid": "20_10254788818-1778741184815-813839",
                    "__client_time__": 1780054345326
                }
            ]
        },
        {
            "contents": [
                {
                    "pid": "blog",
                    "ref": "https://blog.csdn.net/?spm=1000.2115.3001.4477",
                    "curl": "https://blog.csdn.net/nav/back-end",
                    "dest": "",
                    "spm": "1001.2100.3001.10568",
                    "extra": "{\"version\":\"new\",\"index\":14,\"navType\":\"\"}",
                    "t": "1780054345",
                    "eleTop": "2228",
                    "cCookie": "c_ab_test=1;c_session_id=10_1780054248812.664669;c_first_ref=www.baidu.com;c_first_page=https%3A//www.csdn.net/;c_dsid=11_1780054248233.279113;c_segment=15;c_bot_session=1780054249ee42a0c09e4bdc24;c_sid=7210a52bad596b8cb321916fbe7708ba;c_bot_token=1001780054249ee42a0c09e4bdc24d7c7f3;c_bot_rules=-;c_bot_score=100;c_bot_fp=e58771ff07327ed9331e9d3e55e2966d;c_pref=https%3A//www.csdn.net/;c_ref=https%3A//blog.csdn.net/%3Fspm%3D1000.2115.3001.4477;c_page_id=default;c_tos=tfsqpv;",
                    "__time__": 1780054345,
                    "urn": "1780054345327-6e3162bc-bd5e-4a0e-bd12-742952238ce6",
                    "pv_urn": "1780054339024-f20e988f-83bf-4bc3-9683-ab63ec28daf9",
                    "hca": "D0D984181634D4BE",
                    "log_id": "271",
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
                    "cid": "10_7106187130-1778741186254-512959",
                    "uid": "",
                    "sid": "10_1780054248812.664669",
                    "dc_sid": "7210a52bad596b8cb321916fbe7708ba",
                    "did": "10_7106187130-1778741186254-512959",
                    "utm": "",
                    "platform": "PC",
                    "fid": "20_10254788818-1778741184815-813839",
                    "__client_time__": 1780054345328
                }
            ]
        },
        {
            "contents": [
                {
                    "pid": "blog",
                    "ref": "https://blog.csdn.net/?spm=1000.2115.3001.4477",
                    "curl": "https://blog.csdn.net/nav/back-end",
                    "dest": "https://blog.csdn.net/user340/article/details/161188508",
                    "spm": "1001.2100.3001.7377",
                    "extra": "{\"version\":\"new\",\"index\":15,\"navType\":\"\"}",
                    "mod": "",
                    "dist_request_id": "1780054339803_00465",
                    "ab_strategy": "default",
                    "index": "14",
                    "style": "PIC_V2_11",
                    "strategy": "classify_tag",
                    "t": "1780054345",
                    "eleTop": "2282",
                    "cCookie": "c_ab_test=1;c_session_id=10_1780054248812.664669;c_first_ref=www.baidu.com;c_first_page=https%3A//www.csdn.net/;c_dsid=11_1780054248233.279113;c_segment=15;c_bot_session=1780054249ee42a0c09e4bdc24;c_sid=7210a52bad596b8cb321916fbe7708ba;c_bot_token=1001780054249ee42a0c09e4bdc24d7c7f3;c_bot_rules=-;c_bot_score=100;c_bot_fp=e58771ff07327ed9331e9d3e55e2966d;c_pref=https%3A//www.csdn.net/;c_ref=https%3A//blog.csdn.net/%3Fspm%3D1000.2115.3001.4477;c_page_id=default;c_tos=tfsqpv;",
                    "__time__": 1780054345,
                    "urn": "1780054345328-e07abe23-91ef-43af-86a8-e1afd5a309d5",
                    "pv_urn": "1780054339024-f20e988f-83bf-4bc3-9683-ab63ec28daf9",
                    "hca": "D0D984181634D4BE",
                    "log_id": "272",
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
                    "cid": "10_7106187130-1778741186254-512959",
                    "uid": "",
                    "sid": "10_1780054248812.664669",
                    "dc_sid": "7210a52bad596b8cb321916fbe7708ba",
                    "did": "10_7106187130-1778741186254-512959",
                    "utm": "",
                    "platform": "PC",
                    "fid": "20_10254788818-1778741184815-813839",
                    "__client_time__": 1780054345330
                }
            ]
        },
        {
            "contents": [
                {
                    "pid": "blog",
                    "ref": "https://blog.csdn.net/?spm=1000.2115.3001.4477",
                    "curl": "https://blog.csdn.net/nav/back-end",
                    "dest": "https://blog.csdn.net/user340/article/details/161188508",
                    "spm": "1001.2100.3001.7377",
                    "extra": "{\"version\":\"new\",\"index\":15,\"navType\":\"\"}",
                    "mod": "",
                    "dist_request_id": "1780054339803_00465",
                    "ab_strategy": "default",
                    "index": "14",
                    "style": "PIC_V2_11",
                    "strategy": "classify_tag",
                    "t": "1780054345",
                    "eleTop": "2310",
                    "cCookie": "c_ab_test=1;c_session_id=10_1780054248812.664669;c_first_ref=www.baidu.com;c_first_page=https%3A//www.csdn.net/;c_dsid=11_1780054248233.279113;c_segment=15;c_bot_session=1780054249ee42a0c09e4bdc24;c_sid=7210a52bad596b8cb321916fbe7708ba;c_bot_token=1001780054249ee42a0c09e4bdc24d7c7f3;c_bot_rules=-;c_bot_score=100;c_bot_fp=e58771ff07327ed9331e9d3e55e2966d;c_pref=https%3A//www.csdn.net/;c_ref=https%3A//blog.csdn.net/%3Fspm%3D1000.2115.3001.4477;c_page_id=default;c_tos=tfsqpv;",
                    "__time__": 1780054345,
                    "urn": "1780054345330-71751082-99d8-4bdc-8bd8-c57ccabf24c0",
                    "pv_urn": "1780054339024-f20e988f-83bf-4bc3-9683-ab63ec28daf9",
                    "hca": "D0D984181634D4BE",
                    "log_id": "273",
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
                    "cid": "10_7106187130-1778741186254-512959",
                    "uid": "",
                    "sid": "10_1780054248812.664669",
                    "dc_sid": "7210a52bad596b8cb321916fbe7708ba",
                    "did": "10_7106187130-1778741186254-512959",
                    "utm": "",
                    "platform": "PC",
                    "fid": "20_10254788818-1778741184815-813839",
                    "__client_time__": 1780054345332
                }
            ]
        },
        {
            "contents": [
                {
                    "pid": "blog",
                    "ref": "https://blog.csdn.net/?spm=1000.2115.3001.4477",
                    "curl": "https://blog.csdn.net/nav/back-end",
                    "dest": "",
                    "spm": "1001.2100.3001.10568",
                    "extra": "{\"version\":\"new\",\"index\":15,\"navType\":\"\"}",
                    "t": "1780054345",
                    "eleTop": "2365",
                    "cCookie": "c_ab_test=1;c_session_id=10_1780054248812.664669;c_first_ref=www.baidu.com;c_first_page=https%3A//www.csdn.net/;c_dsid=11_1780054248233.279113;c_segment=15;c_bot_session=1780054249ee42a0c09e4bdc24;c_sid=7210a52bad596b8cb321916fbe7708ba;c_bot_token=1001780054249ee42a0c09e4bdc24d7c7f3;c_bot_rules=-;c_bot_score=100;c_bot_fp=e58771ff07327ed9331e9d3e55e2966d;c_pref=https%3A//www.csdn.net/;c_ref=https%3A//blog.csdn.net/%3Fspm%3D1000.2115.3001.4477;c_page_id=default;c_tos=tfsqpv;",
                    "__time__": 1780054345,
                    "urn": "1780054345332-81d92c16-a781-4aff-a340-d03ea7b3037a",
                    "pv_urn": "1780054339024-f20e988f-83bf-4bc3-9683-ab63ec28daf9",
                    "hca": "D0D984181634D4BE",
                    "log_id": "274",
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
                    "cid": "10_7106187130-1778741186254-512959",
                    "uid": "",
                    "sid": "10_1780054248812.664669",
                    "dc_sid": "7210a52bad596b8cb321916fbe7708ba",
                    "did": "10_7106187130-1778741186254-512959",
                    "utm": "",
                    "platform": "PC",
                    "fid": "20_10254788818-1778741184815-813839",
                    "__client_time__": 1780054345333
                }
            ]
        },
        {
            "contents": [
                {
                    "pid": "blog",
                    "ref": "https://blog.csdn.net/?spm=1000.2115.3001.4477",
                    "curl": "https://blog.csdn.net/nav/back-end",
                    "dest": "",
                    "spm": "1001.2100.3001.7371",
                    "extra": "{\"version\":\"new\"}",
                    "t": "1780054345",
                    "eleTop": "2238.5",
                    "cCookie": "c_ab_test=1;c_session_id=10_1780054248812.664669;c_first_ref=www.baidu.com;c_first_page=https%3A//www.csdn.net/;c_dsid=11_1780054248233.279113;c_segment=15;c_bot_session=1780054249ee42a0c09e4bdc24;c_sid=7210a52bad596b8cb321916fbe7708ba;c_bot_token=1001780054249ee42a0c09e4bdc24d7c7f3;c_bot_rules=-;c_bot_score=100;c_bot_fp=e58771ff07327ed9331e9d3e55e2966d;c_pref=https%3A//www.csdn.net/;c_ref=https%3A//blog.csdn.net/%3Fspm%3D1000.2115.3001.4477;c_page_id=default;c_tos=tfsqpv;",
                    "__time__": 1780054345,
                    "urn": "1780054345334-125d76dd-553e-4b12-ae04-df8431a1a3dd",
                    "pv_urn": "1780054339024-f20e988f-83bf-4bc3-9683-ab63ec28daf9",
                    "hca": "D0D984181634D4BE",
                    "log_id": "275",
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
                    "cid": "10_7106187130-1778741186254-512959",
                    "uid": "",
                    "sid": "10_1780054248812.664669",
                    "dc_sid": "7210a52bad596b8cb321916fbe7708ba",
                    "did": "10_7106187130-1778741186254-512959",
                    "utm": "",
                    "platform": "PC",
                    "fid": "20_10254788818-1778741184815-813839",
                    "__client_time__": 1780054345335
                }
            ]
        },
        {
            "contents": [
                {
                    "pid": "blog",
                    "ref": "https://blog.csdn.net/?spm=1000.2115.3001.4477",
                    "curl": "https://blog.csdn.net/nav/back-end",
                    "dest": "",
                    "spm": "1001.2100.3001.7371",
                    "extra": "{\"version\":\"new\"}",
                    "t": "1780054345",
                    "eleTop": "2298.5",
                    "cCookie": "c_ab_test=1;c_session_id=10_1780054248812.664669;c_first_ref=www.baidu.com;c_first_page=https%3A//www.csdn.net/;c_dsid=11_1780054248233.279113;c_segment=15;c_bot_session=1780054249ee42a0c09e4bdc24;c_sid=7210a52bad596b8cb321916fbe7708ba;c_bot_token=1001780054249ee42a0c09e4bdc24d7c7f3;c_bot_rules=-;c_bot_score=100;c_bot_fp=e58771ff07327ed9331e9d3e55e2966d;c_pref=https%3A//www.csdn.net/;c_ref=https%3A//blog.csdn.net/%3Fspm%3D1000.2115.3001.4477;c_page_id=default;c_tos=tfsqpv;",
                    "__time__": 1780054345,
                    "urn": "1780054345336-bac89ee1-2b45-40be-82a4-19ebb59a8395",
                    "pv_urn": "1780054339024-f20e988f-83bf-4bc3-9683-ab63ec28daf9",
                    "hca": "D0D984181634D4BE",
                    "log_id": "276",
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
                    "cid": "10_7106187130-1778741186254-512959",
                    "uid": "",
                    "sid": "10_1780054248812.664669",
                    "dc_sid": "7210a52bad596b8cb321916fbe7708ba",
                    "did": "10_7106187130-1778741186254-512959",
                    "utm": "",
                    "platform": "PC",
                    "fid": "20_10254788818-1778741184815-813839",
                    "__client_time__": 1780054345337
                }
            ]
        }
    ]
}
data = json.dumps(data, separators=(',', ':'))
response = requests.post(url, headers=headers, data=data)

print(response.text)
print(response)