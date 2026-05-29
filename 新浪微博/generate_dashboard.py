"""
微博全量数据仪表盘 v3.0
热搜 + 话题榜单 + 排行 + 搜索 + 话题分类 + 收藏 + Feed
"""

import json
import os
import re
from datetime import datetime


ICON_FIRE = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#ff4d4d" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2C10 6 8 8 5 11c-3 3-3 7 0 10 3 3 9 3 12 0 3-3 4-7 0-11-1 2-2 3-3 3-1 0-2-1-2-2 0-2 2-5 2-5z"/></svg>'
ICON_CHART = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#ffa940" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="20" x2="4" y2="14"/><line x1="9" y1="20" x2="9" y2="8"/><line x1="14" y1="20" x2="14" y2="12"/><line x1="19" y1="20" x2="19" y2="4"/></svg>'
ICON_RANK = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#00d4aa" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 20V10"/><path d="M12 20V4"/><path d="M18 20V14"/><circle cx="6" cy="6" r="2"/><circle cx="12" cy="2" r="2"/><circle cx="18" cy="10" r="2"/></svg>'
ICON_SEARCH = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#7c5cfc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>'
ICON_TOPIC = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#ff85c0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 5l-2 14"/><path d="M16 5l-2 14"/><path d="M5 9h14"/><path d="M4 15h14"/></svg>'
ICON_FAV = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#ffc53d" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>'
ICON_FEED = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#40a9ff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 11a9 9 0 0 1 9 9"/><path d="M4 4a16 16 0 0 1 16 16"/><circle cx="5" cy="19" r="1"/></svg>'


def load_all():
    d = {}
    for name in ("hot_search", "bands", "extra_rankings", "search", "stopic", "favorites", "feed"):
        try:
            with open(f"output/{name}.json", encoding="utf-8") as f:
                d[name] = json.load(f)
        except:
            d[name] = {}
    return d


def strip(text, n=200):
    if not text:
        return ""
    c = re.sub(r"<[^>]+>", "", str(text))
    return c[:n] + ("..." if len(c) > n else "")


def build_hot_search_panel(hs_full, hs_side):
    rows_hs = ""
    for item in hs_full:
        icon = item.get("icon_desc") or ""
        badge = ""
        if icon:
            c = {"热":"#ff3852","新":"#ff9406","沸":"#ff3852","荐":"#00b7ee","商":"#00b7ee","首发":"#ff6b35"}.get(icon,"#888")
            badge = f'<span class="bdg" style="background:{c}">{icon}</span>'
        rows_hs += f'<div class="row"><span class="rk rk-{item["rank"]}">{item["rank"]}</span><div class="b"><span class="w">{item["word"]} {badge}</span><span class="d">{item.get("description","")}</span></div></div>'

    rows_sb = ""
    for item in hs_side:
        icon = item.get("icon_desc") or ""
        badge = ""
        if icon:
            c = {"热":"#ff3852","新":"#ff9406","沸":"#ff3852","荐":"#00b7ee"}.get(icon,"#888")
            badge = f'<span class="bdg" style="background:{c}">{icon}</span>'
        desc = item.get("description","")
        if desc and str(desc).isdigit():
            desc = f"{int(desc):,}"
        rows_sb += f'<div class="row"><div class="b fl"><span class="w">{item["word"]} {badge}</span><span class="d">{desc}</span></div></div>'
    return rows_hs, rows_sb


def build_band_panels(bands):
    tabs = ""
    panels = ""
    idx = 0
    for bname, bdata in bands.items():
        a = "a" if idx == 0 else ""
        tabs += f'<button class="tb {a}" onclick="sw(this,\'bp-{idx}\')">{bname}<span class="c">{bdata.get("count",0)}</span></button>'
        items = bdata.get("items", [])
        rows = ""
        for item in items:
            icon = item.get("icon_desc") or ""
            badge = ""
            if icon:
                c = {"热":"#ff3852","新":"#ff9406","沸":"#ff3852","荐":"#00b7ee"}.get(icon,"#888")
                badge = f'<span class="bdg" style="background:{c}">{icon}</span>'
            num = item.get("num", 0)
            ns = f"<span class='nm'>{int(num):,}</span>" if num else ""
            w = item.get("word") or item.get("title") or ""
            desc = strip(item.get("description","") or item.get("address",""))
            rows += f'<div class="row"><div class="b"><span class="w">{w} {badge}</span><span class="d">{desc}</span></div>{ns}</div>'
        panels += f'<div id="bp-{idx}" class="pn {a}"><div class="cd">{rows}</div></div>'
        idx += 1
    return tabs, panels


def build_extra_rankings_panel(data):
    tabs = ""
    panels = ""
    idx = 0

    trend = data.get("trend_rank", {})
    trend_items = trend.get("items", [])
    a0 = "a" if trend_items else ""
    if trend_items:
        tabs += f'<button class="tb {a0}" onclick="sw(this,\'er-{idx}\')">热搜排行<span class="c">{len(trend_items)}</span></button>'
        rows = ""
        for item in trend_items:
            word = item.get("word") or item.get("name") or "-"
            note = item.get("note") or item.get("description") or ""
            rank = item.get("rank", 0)
            rows += f'<div class="row"><span class="rk rk-{rank}">{rank}</span><div class="b"><span class="w">{word}</span><span class="d">{note}</span></div></div>'
        panels += f'<div id="er-{idx}" class="pn {a0}"><div class="cd">{rows}</div></div>'
        idx += 1

    movie = data.get("movie_top", {})
    movie_items = movie.get("items", [])
    a1 = "a" if not trend_items and movie_items else ""
    if movie_items:
        tabs += f'<button class="tb {a1}" onclick="sw(this,\'er-{idx}\')">电影排行<span class="c">{len(movie_items)}</span></button>'
        rows = ""
        for item in movie_items:
            name = item.get("display_name") or item.get("name") or "-"
            dirs = item.get("directors") or ""
            actors = (item.get("actors") or "")[:60]
            hot = item.get("hot_value") or ""
            subs = item.get("subtitle") or ""
            rows += '<div class="row"><div class="b">'
            rows += f'<span class="w">{name}</span>'
            if dirs:
                rows += f'<span class="d">导演: {strip(dirs,80)}</span>'
            if actors:
                rows += f'<span class="d">主演: {strip(actors,80)}</span>'
            if subs:
                rows += f'<span class="d">{strip(subs,60)}</span>'
            rows += '</div>'
            if hot:
                rows += f'<span class="nm">{hot}</span>'
            rows += '</div>'
        panels += f'<div id="er-{idx}" class="pn {a1}"><div class="cd">{rows}</div></div>'
        idx += 1

    return tabs, panels


def build_search_panel(data):
    tabs = ""
    panels = ""
    idx = 0

    sa = data.get("search_all", {})
    a0 = "a" if sa else ""
    if sa:
        keyword = sa.get("keyword", "")
        total = sa.get("total", 0)
        tabs += f'<button class="tb {a0}" onclick="sw(this,\'sr-{idx}\')">综合搜索<span class="c">{total}</span></button>'
        sd = sa.get("data", {})
        rows = ""
        card = sd.get("cardlistInfo", {})
        cards = sd.get("cards", [])
        if card:
            rows += f'<div class="row"><div class="b"><span class="w">关键词: {keyword}</span><span class="d">共 {total} 条结果</span></div></div>'
        for card in cards[:20]:
            mg = card.get("mblog", {}) or card.get("card_group", [{}])[0] if card.get("card_group") else {}
            mg = mg or {}
            text = strip(mg.get("text", ""), 120)
            user = mg.get("user", {}).get("screen_name", "")
            if text or user:
                rows += f'<div class="row"><div class="b"><span class="w">{text}</span><span class="d">{user}</span></div></div>'
        panels += f'<div id="sr-{idx}" class="pn {a0}"><div class="cd">{rows}</div></div>'
        idx += 1

    sw = data.get("search_weibo", {})
    a1 = "a" if not sa and sw else ""
    if sw:
        keyword = sw.get("keyword", "")
        items = sw.get("items", [])
        tabs += f'<button class="tb {a1}" onclick="sw(this,\'sr-{idx}\')">微博搜索<span class="c">{len(items)}</span></button>'
        rows = ""
        for s in items:
            text = strip(s.get("text", ""), 120)
            user = s.get("user", "")
            time = s.get("created_at", "")
            rep = s.get("reposts_count", 0)
            com = s.get("comments_count", 0)
            att = s.get("attitudes_count", 0)
            rows += f'<div class="row"><div class="b"><span class="w">{text}</span><span class="d">{user} · {time}</span></div><span class="nm" style="color:#888;font-size:12px;white-space:nowrap;">转发{rep} 评论{com} 赞{att}</span></div>'
        panels += f'<div id="sr-{idx}" class="pn {a1}"><div class="cd">{rows}</div></div>'
        idx += 1

    return tabs, panels


def build_stopic_panel(items):
    rows = ""
    for item in items:
        name = item.get("name") or item.get("cate_name") or "-"
        desc = item.get("description") or item.get("desc") or ""
        num = item.get("count") or item.get("num") or 0
        rows += f'<div class="row"><div class="b"><span class="w">{name}</span><span class="d">{strip(desc,80)}</span></div><span class="nm">{num}</span></div>'
    return rows


def build_favorites_panel(data):
    tabs = ""
    panels = ""

    fav = data.get("favorites", {})
    items = fav.get("items", [])
    if items:
        a = "a"
        tabs += f'<button class="tb {a}" onclick="sw(this,\'fv-0\')">收藏微博<span class="c">{len(items)}</span></button>'
        rows = ""
        for f in items:
            text = strip(f.get("text", ""), 120)
            user = f.get("user", "")
            time = f.get("created_at", "")
            rows += f'<div class="row"><div class="b"><span class="w">{text}</span><span class="d">{user} · {time}</span></div></div>'
        panels += f'<div id="fv-0" class="pn {a}"><div class="cd">{rows}</div></div>'

    tags = data.get("favorite_tags", [])
    if tags:
        a = "a" if not items else ""
        tabs += f'<button class="tb {a}" onclick="sw(this,\'fv-1\')">收藏标签<span class="c">{len(tags)}</span></button>'
        rows = ""
        for tag in tags:
            name = tag.get("name") or tag.get("tag") or "-"
            num = tag.get("count") or tag.get("num") or 0
            rows += f'<div class="row"><div class="b"><span class="w">{name}</span></div><span class="nm">{num}</span></div>'
        panels += f'<div id="fv-1" class="pn {a}"><div class="cd">{rows}</div></div>'

    return tabs, panels


def build_feed_panel(data):
    tabs = ""
    panels = ""

    fg = data.get("feed_groups", {})
    items = fg.get("items", [])
    if items:
        a = "a"
        tabs += f'<button class="tb {a}" onclick="sw(this,\'fd-0\')">Feed分组<span class="c">{len(items)}</span></button>'
        rows = ""
        for g in items:
            name = g.get("name", "")
            gid = g.get("gid", "")
            rows += f'<div class="row"><div class="b"><span class="w">{name}</span><span class="d">ID: {gid}</span></div></div>'
        panels += f'<div id="fd-0" class="pn {a}"><div class="cd">{rows}</div></div>'

    rt = data.get("repost_timeline", {})
    total = rt.get("total", 0)
    if total:
        a = "a" if not items else ""
        tabs += f'<button class="tb {a}" onclick="sw(this,\'fd-1\')">转发时间线<span class="c">{total}</span></button>'
        rows = f'<div class="row"><div class="b"><span class="w">转发时间线</span><span class="d">共 {total} 条转发记录</span></div></div>'
        panels += f'<div id="fd-1" class="pn {a}"><div class="cd">{rows}</div></div>'

    return tabs, panels


def build(d):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    hs_full = d.get("hot_search", {}).get("hot_search_full", {}).get("items", []) or []
    hs_side = d.get("hot_search", {}).get("hot_search_sidebar", {}).get("items", []) or []
    bands = d.get("bands", {}) or {}
    extra = d.get("extra_rankings", {}) or {}
    search = d.get("search", {}) or {}
    stopic_data = d.get("stopic", {}) or {}
    favorites = d.get("favorites", {}) or {}
    feed = d.get("feed", {}) or {}

    rows_hs, rows_sb = build_hot_search_panel(hs_full, hs_side)
    band_tabs, band_panels = build_band_panels(bands)
    er_tabs, er_panels = build_extra_rankings_panel(extra)
    sr_tabs, sr_panels = build_search_panel(search)
    stopic_items = stopic_data.get("items", [])
    stopic_rows = build_stopic_panel(stopic_items)
    fv_tabs, fv_panels = build_favorites_panel(favorites)
    fd_tabs, fd_panels = build_feed_panel(feed)

    has_extra = bool(er_tabs)
    has_search = bool(sr_tabs)
    has_stopic = len(stopic_items) > 0
    has_fav = bool(fv_tabs)
    has_feed = bool(fd_tabs)

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>微博数据看板</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box;}}
body{{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","PingFang SC","Microsoft YaHei",sans-serif;background:#0a0a0f;color:#e8e8e8;min-height:100vh;}}
.hd{{padding:32px 48px 24px;border-bottom:1px solid rgba(255,255,255,.05);display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;}}
.hd h1{{font-size:24px;font-weight:700;display:flex;align-items:center;gap:10px;letter-spacing:.5px;}}
.hd .sub{{color:#666;font-size:13px;}}
.ct{{max-width:1200px;margin:0 auto;padding:24px;}}

.mtb{{display:flex;gap:2px;margin-bottom:24px;background:rgba(255,255,255,.03);border-radius:10px;padding:3px;overflow-x:auto;}}
.mtb button{{padding:9px 20px;border:none;background:transparent;color:#888;font-size:14px;font-weight:500;border-radius:8px;cursor:pointer;transition:all .2s;display:flex;align-items:center;gap:8px;white-space:nowrap;}}
.mtb button:hover{{color:#fff;background:rgba(255,255,255,.04);}}
.mtb button.a{{color:#fff;background:rgba(255,77,77,.12);}}
.mtb .i{{display:flex;align-items:center;}}

.mpn{{display:none;padding:4px 0;}}
.mpn.a{{display:block;}}

.stb{{display:flex;gap:2px;margin-bottom:14px;background:rgba(255,255,255,.02);border-radius:8px;padding:2px;overflow-x:auto;}}
.stb .tb{{padding:6px 16px;border:none;background:transparent;color:#888;font-size:13px;border-radius:6px;cursor:pointer;white-space:nowrap;transition:all .2s;display:flex;align-items:center;gap:5px;}}
.stb .tb:hover{{color:#ddd;background:rgba(255,255,255,.04);}}
.stb .tb.a{{color:#fff;background:rgba(255,77,77,.12);}}
.c{{background:rgba(255,77,77,.12);color:#ff4d4d;padding:0 8px;border-radius:8px;font-size:11px;font-weight:600;}}

.pn{{display:none;}}
.pn.a{{display:block;}}

.cd{{background:rgba(255,255,255,.02);border:1px solid rgba(255,255,255,.06);border-radius:12px;overflow:hidden;}}
.row{{display:flex;align-items:flex-start;padding:11px 16px;border-bottom:1px solid rgba(255,255,255,.04);transition:background .15s;}}
.row:hover{{background:rgba(255,255,255,.02);}}
.row:last-child{{border-bottom:none;}}
.rk{{width:28px;height:28px;display:flex;align-items:center;justify-content:center;border-radius:7px;font-weight:700;font-size:13px;margin-right:12px;flex-shrink:0;}}
.rk-1{{background:#ff3852;color:#fff;}}
.rk-2{{background:#ff6b35;color:#fff;}}
.rk-3{{background:#ffa940;color:#fff;}}
.rk-4,.rk-5,.rk-6,.rk-7,.rk-8,.rk-9,.rk-10,.rk-11,.rk-12,.rk-13,.rk-14,.rk-15{{background:rgba(255,255,255,.05);color:#888;}}
.b{{flex:1;min-width:0;}}
.fl{{display:flex;justify-content:space-between;align-items:center;}}
.w{{font-size:14px;line-height:1.5;}}
.d{{display:block;color:#666;font-size:12px;margin-top:1px;}}
.bdg{{display:inline-block;padding:1px 7px;border-radius:8px;font-size:10px;font-weight:600;color:#fff;margin-left:5px;vertical-align:middle;}}
.nm{{color:#ffa940;font-size:13px;font-weight:600;white-space:nowrap;}}
@media(max-width:700px){{.hd{{padding:20px 16px;}}.hd h1{{font-size:20px;}}.ct{{padding:16px;}}}}
</style>
</head>
<body>

<div class="hd">
    <h1>{ICON_FIRE}微博数据看板</h1>
    <span class="sub">{now}</span>
</div>

<div class="ct">
    <div class="mtb">
        <button class="a" onclick="sm(0)"><span class="i">{ICON_FIRE}</span>热搜</button>
        <button onclick="sm(1)"><span class="i">{ICON_CHART}</span>话题榜单</button>"""

    if has_extra:
        html += f'\n        <button onclick="sm({2})"><span class="i">{ICON_RANK}</span>更多排行</button>'
    if has_search:
        html += f'\n        <button onclick="sm({3})"><span class="i">{ICON_SEARCH}</span>搜索</button>'
    if has_stopic:
        html += f'\n        <button onclick="sm({4})"><span class="i">{ICON_TOPIC}</span>话题分类</button>'
    if has_fav:
        html += f'\n        <button onclick="sm({5})"><span class="i">{ICON_FAV}</span>收藏</button>'
    if has_feed:
        html += f'\n        <button onclick="sm({6})"><span class="i">{ICON_FEED}</span>Feed</button>'

    html += """
    </div>

    <div id="mp-0" class="mpn a">
        <div class="stb">
            <button class="tb a" onclick="sw(this,'hs-f')">热搜榜<span class="c">""" + str(len(hs_full)) + """</span></button>
            <button class="tb" onclick="sw(this,'hs-s')">实时热搜<span class="c">""" + str(len(hs_side)) + """</span></button>
        </div>
        <div id="hs-f" class="pn a"><div class="cd">""" + rows_hs + """</div></div>
        <div id="hs-s" class="pn"><div class="cd">""" + rows_sb + """</div></div>
    </div>

    <div id="mp-1" class="mpn">
        <div class="stb">""" + band_tabs + """</div>
        """ + band_panels + """
    </div>"""

    if has_extra:
        html += """
    <div id="mp-2" class="mpn">
        <div class="stb">""" + er_tabs + """</div>
        """ + er_panels + """
    </div>"""

    if has_search:
        html += """
    <div id="mp-3" class="mpn">
        <div class="stb">""" + sr_tabs + """</div>
        """ + sr_panels + """
    </div>"""

    if has_stopic:
        html += """
    <div id="mp-4" class="mpn">
        <div class="cd">""" + stopic_rows + """</div>
    </div>"""

    if has_fav:
        html += """
    <div id="mp-5" class="mpn">
        <div class="stb">""" + fv_tabs + """</div>
        """ + fv_panels + """
    </div>"""

    if has_feed:
        html += """
    <div id="mp-6" class="mpn">
        <div class="stb">""" + fd_tabs + """</div>
        """ + fd_panels + """
    </div>"""

    html += """
</div>

<script>
function sm(i){
    document.querySelectorAll('.mtb button').forEach((t,j)=>t.classList.toggle('a',j===i));
    document.querySelectorAll('.mpn').forEach((p,j)=>p.classList.toggle('a',j===i));
}
function sw(btn,id){
    btn.parentElement.querySelectorAll('.tb').forEach(t=>t.classList.remove('a'));
    btn.classList.add('a');
    btn.closest('.mpn').querySelectorAll('.pn').forEach(p=>p.classList.remove('a'));
    document.getElementById(id).classList.add('a');
}
</script>
</body>
</html>"""

    return html


def main():
    data = load_all()
    html = build(data)
    os.makedirs("output", exist_ok=True)
    path = "output/dashboard.html"
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"OK: {path} ({os.path.getsize(path)//1024}KB)")


if __name__ == "__main__":
    main()