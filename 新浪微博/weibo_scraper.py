"""
微博全量数据采集器 v3.0
热搜 + 话题榜单 + 热搜排行 + 电影排行 + 搜索 + 话题分类 + 收藏 + Feed
"""

import requests
import json
import os
from datetime import datetime


class WeiboScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "accept": "application/json, text/plain, */*",
            "client-version": "3.0.0",
            "referer": "https://weibo.com/",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
            "x-requested-with": "XMLHttpRequest",
            "x-xsrf-token": "VpovZ6qeM-b-U0oEvWETsomS",
            "server-version": "v2026.05.29.2",
        })
        self.session.cookies.update({
            "SUB": "_2AkMdTJcqf8NxqwFRm_4SxGrgaolywg7EieKrEGbxJRMxHRl-yT9xqh1YtRB6Nsy5xWeBJ9TMjZRCtDS_Svp21ZInudjM",
            "SUBP": "0033WrSXqPxfM72-Ws9jqgMF55529P9D9WhhrF2Nr87aVmLbTST22YZl",
            "XSRF-TOKEN": "VpovZ6qeM-b-U0oEvWETsomS",
            "WBPSESS": "w6PQnJHNETvGmhGCZzFKLfEmsyWcOQ2xicE1ZJo2KsUlKhXR1CFfpsICxnTrUhUbaEU4ahCjrH-skciQ9jO0xD10WB8J6ciH0F9e3WobWnGdunRSvOgKbMv6cfCtkXXqWunmH9wxWO6DgamrSncBYBMeF25QWmB1EMFEXzbf0-s=",
        })
        self.base = "https://weibo.com"
        self.output_dir = "output"

    def _get(self, path, params=None):
        try:
            resp = self.session.get(self.base + path, params=params, timeout=10)
            if resp.status_code == 200:
                return resp.json()
            return {"ok": 0}
        except:
            return {"ok": 0}

    def save_json(self, name, data):
        os.makedirs(self.output_dir, exist_ok=True)
        path = os.path.join(self.output_dir, f"{name}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return path

    def collect_hot_search(self):
        print("\n[1] 采集热搜数据...")
        data = self._get("/ajax/side/hotSearch")
        hs_full = {}
        if data.get("ok") == 1:
            items = []
            for item in data.get("data", {}).get("realtime", []):
                items.append({
                    "rank": item.get("rank", 0),
                    "word": item.get("word"),
                    "description": item.get("description"),
                    "icon_desc": item.get("icon_desc"),
                    "word_scheme": item.get("word_scheme"),
                    "emoji": item.get("emoji"),
                })
            hs_full = {"count": len(items), "items": items}
            print(f"  ✅ 热搜完整榜: {len(items)} 条")

        data = self._get("/ajax/side/bandUnified", {"type": "mine", "last_tab": "mine"})
        hs_side = {}
        if data.get("ok") == 1:
            items = [{"word": i.get("word"), "description": i.get("description"), "icon_desc": i.get("icon_desc")} for i in data.get("data", {}).get("realtime", [])]
            hs_side = {"count": len(items), "items": items}
            print(f"  ✅ 侧边栏热搜: {len(items)} 条")
        self.save_json("hot_search", {"hot_search_full": hs_full, "hot_search_sidebar": hs_side})
        return hs_full, hs_side

    def collect_bands(self):
        print("\n[2] 采集话题榜单...")
        band_apis = [
            ("生活榜", "/ajax/statuses/life"),
            ("娱乐榜", "/ajax/statuses/entertainment"),
            ("社会榜", "/ajax/statuses/social"),
            ("我的热门", "/ajax/statuses/mineBand"),
        ]
        bands = {}
        for name, path in band_apis:
            d = self._get(path)
            if d.get("ok") == 1:
                bl = d.get("data", {}).get("band_list", []) or d.get("data", {}).get("realtime", [])
                items = []
                for item in bl:
                    items.append({
                        "word": item.get("word"),
                        "word_scheme": item.get("word_scheme"),
                        "description": item.get("description") or item.get("note", ""),
                        "icon_desc": item.get("small_icon_desc") or item.get("icon_desc", ""),
                        "num": item.get("num", 0),
                        "onboard_time": item.get("onboard_time"),
                    })
                bands[name] = {"count": len(items), "items": items}
                print(f"  ✅ {name}: {len(items)} 条")

        d = self._get("/ajax/statuses/place")
        if d.get("ok") == 1:
            items = [{"title": i.get("title"), "address": i.get("address"), "poiid": i.get("poiid")} for i in d.get("data", {}).get("pois", [])]
            bands["地区榜"] = {"count": len(items), "items": items}
            print(f"  ✅ 地区榜: {len(items)} 条")
        self.save_json("bands", bands)
        return bands

    def collect_extra_rankings(self):
        print("\n[3] 采集其他榜单...")
        result = {}

        d = self._get("/ajax/statuses/trendRank")
        if d.get("ok") == 1:
            items = d.get("data", [])
            result["trend_rank"] = {"count": len(items), "items": items}
            print(f"  ✅ 热搜排行: {len(items)} 条")

        d = self._get("/ajax/movie/hot_top")
        if d.get("ok") == 1:
            lst = d.get("data", {}).get("list", [])
            items = []
            for i in lst:
                items.append({
                    "name": i.get("name"),
                    "display_name": i.get("display_name"),
                    "directors": i.get("directors"),
                    "actors": i.get("actors"),
                    "subtitle": i.get("subtitle"),
                    "hot_value": i.get("hot_value"),
                })
            result["movie_top"] = {"count": len(items), "items": items}
            print(f"  ✅ 电影排行: {len(items)} 部")
        self.save_json("extra_rankings", result)
        return result

    def collect_search(self):
        print("\n[4] 采集搜索数据...")
        result = {}
        keyword = "热搜"
        d = self._get("/ajax/search/all", {"q": keyword, "page": 1})
        if d.get("ok") == 1:
            result["search_all"] = {"keyword": keyword, "total": d.get("total_number", 0), "data": d.get("data", {})}
            print(f"  ✅ 综合搜索 [{keyword}]: {d.get('total_number', 0)} 条")

        d = self._get("/ajax/statuses/search", {"q": keyword, "page": 1})
        statuses = d.get("statuses", [])
        if statuses:
            items = []
            for s in statuses[:15]:
                items.append({
                    "id": s.get("idstr"),
                    "text": s.get("text", "")[:200],
                    "created_at": s.get("created_at"),
                    "user": s.get("user", {}).get("screen_name", ""),
                    "reposts_count": s.get("reposts_count"),
                    "comments_count": s.get("comments_count"),
                    "attitudes_count": s.get("attitudes_count"),
                })
            result["search_weibo"] = {"keyword": keyword, "count": len(items), "items": items}
            print(f"  ✅ 微博搜索 [{keyword}]: {len(items)} 条")
        self.save_json("search", result)
        return result

    def collect_stopic(self):
        print("\n[5] 采集话题分类...")
        d = self._get("/ajax/stopic/cates")
        items = d.get("data", [])
        if items:
            result = {"count": len(items), "items": items}
            print(f"  ✅ 话题分类: {len(items)} 个")
        else:
            result = {}
        self.save_json("stopic", result)
        return result

    def collect_favorites(self):
        print("\n[6] 采集收藏数据...")
        d = self._get("/ajax/favorites/all_fav", {"page": 1})
        result = {}
        if d.get("ok") == 1:
            favs = d.get("data", [])
            items = []
            for f in favs:
                s = f.get("status", {})
                items.append({
                    "id": s.get("idstr"),
                    "text": s.get("text", "")[:200] if s.get("text") else "",
                    "created_at": s.get("created_at"),
                    "user": s.get("user", {}).get("screen_name", "") if s.get("user") else "",
                })
            result["favorites"] = {"count": len(items), "items": items}
            print(f"  ✅ 全部收藏: {len(items)} 条")

        d2 = self._get("/ajax/favorites/tags")
        if d2.get("ok") == 1:
            result["favorite_tags"] = d2.get("data", [])
            print(f"  ✅ 收藏标签: {len(result['favorite_tags'])} 个")
        self.save_json("favorites", result)
        return result

    def collect_feed(self):
        print("\n[7] 采集Feed数据...")
        result = {}

        d = self._get("/ajax/feed/allGroups")
        if d.get("ok") == 1:
            groups = d.get("groups", [])
            items = [{"gid": g.get("gid"), "name": g.get("name")} for g in groups]
            result["feed_groups"] = {"count": len(items), "items": items}
            print(f"  ✅ Feed分组: {len(items)} 个")

        d = self._get("/ajax/statuses/repostTimeline")
        if d.get("ok") == 1:
            total = d.get("total_number", 0)
            result["repost_timeline"] = {"total": total}
            print(f"  ✅ 转发时间线: {total} 条")
        self.save_json("feed", result)
        return result

    def collect_all(self):
        print("=" * 60)
        print("  微博全量数据采集 v3.0")
        print(f"  时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)

        hs_full, hs_side = self.collect_hot_search()
        bands = self.collect_bands()
        extra = self.collect_extra_rankings()
        search = self.collect_search()
        stopic = self.collect_stopic()
        fav = self.collect_favorites()
        feed = self.collect_feed()

        summary = {}
        summary["热搜完整榜"] = hs_full.get("count", 0)
        summary["侧边栏热搜"] = hs_side.get("count", 0)
        for k, v in bands.items():
            summary[k] = v["count"]
        if extra.get("trend_rank"):
            summary["热搜排行"] = extra["trend_rank"]["count"]
        if extra.get("movie_top"):
            summary["电影排行"] = extra["movie_top"]["count"]
        if search.get("search_all"):
            summary["综合搜索"] = search["search_all"]["total"]
        if search.get("search_weibo"):
            summary["微博搜索"] = search["search_weibo"]["count"]
        if stopic.get("count"):
            summary["话题分类"] = stopic["count"]
        if fav.get("favorites"):
            summary["收藏微博"] = fav["favorites"]["count"]
        if fav.get("favorite_tags"):
            summary["收藏标签"] = len(fav["favorite_tags"])
        if feed.get("feed_groups"):
            summary["Feed分组"] = feed["feed_groups"]["count"]
        if feed.get("repost_timeline"):
            summary["转发时间线"] = feed["repost_timeline"]["total"]

        self.save_json("summary", {"time": datetime.now().isoformat(), "summary": summary})

        print("\n" + "=" * 60)
        print("✅ 采集完成!")
        for k, v in summary.items():
            print(f"   {k}: {v}")
        print("=" * 60)


if __name__ == "__main__":
    WeiboScraper().collect_all()