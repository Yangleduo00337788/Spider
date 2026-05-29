"""
淘宝搜索商品爬虫 (Playwright 浏览器自动化)
==========================================

数据来源: Ice.js SSR 渲染的搜索页面, 商品数据通过 DOM 提取
目标页面: https://s.taobao.com/search?q={keyword}&page={page}

核心发现:
- 淘宝 PC 搜索使用 Ice.js (pc-search-2024/1.8.44) 框架
- 商品数据由 JS 动态渲染到 DOM, 不走传统 XHR/Fetch API
- 传统 requests 只能拿到空壳 HTML (骨架屏), 必须用浏览器渲染
- MTOP API (h5api.m.taobao.com) 只返回推荐/横幅等辅助数据
- 商品数据 CSS Module 类名模式:
  - 卡片容器: [class*="doubleCardWrapperAdapt"]
  - 标题: [class*="Title--"]
  - 价格整数: [class*="priceInt--"]
  - 价格小数: [class*="priceFloat--"]
  - 销量: [class*="realSales--"]
  - 店铺: [class*="ShopName--"]
  - 图片: [class*="mainPic--"] img

认证要求:
- 需要登录态 Cookie (_m_h5_tk, lgc, dnk 等)
- 首次使用需手动登录一次, Playwright 会保存 Cookie 到 userDataDir

依赖安装:
  pip install playwright
  (使用系统 Chrome, 无需 playwright install chromium)
"""

import asyncio
import json
import csv
import re
import sys
import time
from dataclasses import dataclass, field, asdict
from typing import Optional
from pathlib import Path

from playwright.async_api import async_playwright, Page, BrowserContext


# ============================================================
# 数据模型
# ============================================================

@dataclass
class Product:
    """商品数据结构"""
    nid: str = ""               # 商品ID
    title: str = ""             # 标题
    price: str = ""             # 价格
    price_wl: str = ""          # 促销价(划线价)
    sales: str = ""             # 销量
    shop_name: str = ""         # 店铺名称
    shop_url: str = ""          # 店铺链接
    location: str = ""          # 发货地
    img_url: str = ""           # 主图
    detail_url: str = ""        # 详情链接
    is_tmall: bool = False      # 是否天猫
    is_ad: bool = False         # 是否广告
    delivery: str = ""          # 发货信息
    icons: list = field(default_factory=list)  # 标签图标


# ============================================================
# 配置
# ============================================================

BASE_DIR = Path(__file__).parent
USER_DATA_DIR = BASE_DIR / "chrome_user_data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)


# ============================================================
# CSS 选择器 (Ice.js CSS Modules 生成的类名模式)
# ============================================================

class Selectors:
    """CSS 选择器常量, 基于 pc-search-2024/1.8.44 CSS Modules"""
    # 商品卡片容器
    CARD = '[class*="doubleCardWrapperAdapt"], [class*="card--"]'

    # 跳过非商品卡片 (筛选标签等)
    FILTER_CARD = '[class*="filterCard"], [class*="tagCard"]'

    # 商品标题
    TITLE = '[class*="Title--"] a, [class*="title--"] a, [class*="cardTitle--"]'

    # 价格
    PRICE_INT = '[class*="priceInt--"]'
    PRICE_FLOAT = '[class*="priceFloat--"]'
    PRICE_WL = '[class*="pricewl--"], [class*="priceLine--"], [class*="originPrice--"]'

    # 销量
    SALES = '[class*="realSales--"], [class*="RealSales--"], [class*="sales--"]'

    # 店铺
    SHOP = '[class*="ShopName--"], [class*="shopName--"], [class*="shop--"] a'
    SHOP_LINK = '[class*="ShopName--"] a, [class*="shop--"] a'

    # 发货地
    LOCATION = '[class*="Location--"], [class*="location--"], [class*="delivery--"]'

    # 商品链接
    ITEM_LINK = 'a[href*="item.taobao.com"], a[href*="detail.tmall.com"]'

    # 主图
    MAIN_PIC = '[class*="mainPic--"] img, [class*="MainPic--"] img'

    # 天猫标识
    TMALL_ICON = 'img[src*="tmall"]'

    # 广告标识
    AD_ICON = '[class*="adIcon--"], [class*="ad--"], [class*="adTag--"]'

    # 分页
    NEXT_PAGE = 'a[class*="next--"], .pagination a.next, a.J_Ajax.num.icon-tag'

    # 总结果数
    TOTAL_INFO = '[class*="total--"], [class*="resultTips--"]'

    # 加载完成标识 - 商品卡片出现
    LOADED = '[class*="doubleCardWrapperAdapt"], [class*="itemWrapper--"]'


# ============================================================
# 核心爬虫
# ============================================================

class TaobaoSearchCrawler:
    """淘宝搜索爬虫"""

    def __init__(self, headless: bool = False):
        self.headless = headless
        self.browser = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    async def init_browser(self) -> BrowserContext:
        """初始化浏览器, 使用持久化上下文保存登录态"""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch_persistent_context(
            user_data_dir=str(USER_DATA_DIR),
            headless=self.headless,
            channel="chrome",  # 使用系统 Chrome, 无需额外下载 Chromium
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-infobars",
                "--disable-dev-shm-usage",
            ],
            viewport={"width": 1920, "height": 1080},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/148.0.0.0 Safari/537.36"
            ),
            locale="zh-CN",
            timezone_id="Asia/Shanghai",
        )
        self.context = self.browser
        return self.context

    async def ensure_login(self, max_retries: int = 3) -> bool:
        """确保已登录, 未登录则等待用户手动登录"""
        self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()
        await self.page.goto("https://www.taobao.com/", wait_until="domcontentloaded", timeout=30000)

        for attempt in range(max_retries):
            await asyncio.sleep(2)
            logged_in = await self._check_login()
            if logged_in:
                print("[OK] 已登录")
                return True

            if attempt < max_retries - 1:
                print(f"[WAIT] 未登录, 请在浏览器中手动登录 (尝试 {attempt + 1}/{max_retries})...")
                await asyncio.sleep(30)
            else:
                print("[FAIL] 登录超时, 请重新运行")
                return False
        return False

    async def _check_login(self) -> bool:
        """检查登录状态"""
        try:
            cookies = await self.context.cookies("https://www.taobao.com")
            for c in cookies:
                if c["name"] == "lgc" and c["value"]:
                    return True
            # 也检查页面是否有登录用户元素
            user_el = await self.page.query_selector('[class*="site-nav-user"], .site-nav-login')
            if user_el:
                text = await user_el.inner_text()
                if "登录" not in text:
                    return True
        except Exception:
            pass
        return False

    async def search(
        self,
        keyword: str,
        page_num: int = 1,
        sort: str = "_coefp",
        max_retries: int = 3,
    ) -> list[Product]:
        """搜索商品

        Args:
            keyword: 搜索关键词
            page_num: 页码 (从1开始)
            sort: 排序方式
                - _coefp: 综合排序 (默认)
                - sale-desc: 销量优先
                - price-asc: 价格从低到高
                - price-desc: 价格从高到低
            max_retries: 最大重试次数
        """
        from urllib.parse import quote

        encoded_q = quote(keyword)
        url = f"https://s.taobao.com/search?page={page_num}&q={encoded_q}&tab=all&sort={sort}"

        if not self.page:
            self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()

        for attempt in range(max_retries):
            try:
                print(f"[FETCH] 搜索: {keyword}, 第{page_num}页, 排序:{sort}")
                await self.page.goto(url, wait_until="domcontentloaded", timeout=30000)

                # 等待商品卡片渲染
                await self._wait_for_products(timeout=15000)

                # 提取商品数据
                products = await self._extract_products()
                if products:
                    print(f"[OK] 第{page_num}页提取到 {len(products)} 个商品")
                    return products

                print(f"[WARN] 第{page_num}页未提取到商品, 可能被反爬, 重试 {attempt + 1}/{max_retries}")
                await asyncio.sleep(3)

            except Exception as e:
                print(f"[ERR] 第{page_num}页请求失败: {e}, 重试 {attempt + 1}/{max_retries}")
                await asyncio.sleep(3)

        return []

    async def _wait_for_products(self, timeout: int = 15000):
        """等待商品卡片渲染完成"""
        try:
            await self.page.wait_for_selector(Selectors.LOADED, timeout=timeout)
            await self.page.wait_for_timeout(2000)  # 额外等待确保数据完全渲染
        except Exception:
            pass

        # 滚动触发懒加载
        await self.page.evaluate("""
            () => {
                const height = document.body.scrollHeight;
                for (let i = 0; i < 5; i++) {
                    window.scrollTo(0, height * i / 5);
                }
            }
        """)
        await self.page.wait_for_timeout(1000)

    async def _extract_products(self) -> list[Product]:
        """从 DOM 提取商品数据"""
        products_data = await self.page.evaluate("""
            () => {
                const products = [];
                const cards = document.querySelectorAll('[class*="doubleCardWrapperAdapt"]');

                cards.forEach((card, idx) => {
                    // 标题
                    const titleEl = card.querySelector('[class*="Title--"] a, [class*="title--"] a');
                    const title = titleEl ? titleEl.textContent.trim() : '';

                    // 跳过非商品卡片 (标题过短的可能是筛选标签)
                    if (!title || title.length < 5) return;

                    // 价格
                    const priceInt = card.querySelector('[class*="priceInt--"]');
                    const priceFloat = card.querySelector('[class*="priceFloat--"]');
                    let price = '';
                    if (priceInt) {
                        price = priceInt.textContent.trim();
                        if (priceFloat) price += priceFloat.textContent.trim();
                    }

                    // 划线价
                    const priceWl = card.querySelector('[class*="pricewl--"], [class*="priceLine--"]');
                    const pricewl = priceWl ? priceWl.textContent.trim() : '';

                    // 销量
                    const salesEl = card.querySelector('[class*="realSales--"], [class*="RealSales--"]');
                    const sales = salesEl ? salesEl.textContent.trim() : '';

                    // 店铺
                    const shopEl = card.querySelector('[class*="ShopName--"] a, [class*="shopName--"] a, a[class*="shop"]');
                    const shopName = shopEl ? shopEl.textContent.trim() : '';
                    const shopUrl = shopEl ? shopEl.href : '';

                    // 发货地
                    const locEl = card.querySelector('[class*="Location--"], [class*="location--"]');
                    const location = locEl ? locEl.textContent.trim() : '';

                    // 商品链接
                    const linkEl = card.querySelector('a[href*="item.taobao.com"], a[href*="detail.tmall.com"]');
                    const detailUrl = linkEl ? linkEl.href : '';
                    let nid = '';
                    if (detailUrl) {
                        const m = detailUrl.match(/[?&]id=(\\d+)/);
                        if (m) nid = m[1];
                    }

                    // 主图
                    const imgEl = card.querySelector('[class*="mainPic--"] img, img[src*="alicdn.com"], img[src*="taobaocdn.com"]');
                    const imgUrl = imgEl ? (imgEl.src || imgEl.getAttribute('data-src') || '') : '';

                    // 天猫
                    const isTmall = !!card.querySelector('img[src*="tmall"], [class*="tmall"]');

                    // 广告
                    const isAd = !!card.querySelector('[class*="adIcon"], [class*="adTag"]');

                    // 快递/标签
                    const deliveryEl = card.querySelector('[class*="delivery--"], [class*="tips--"]');
                    const delivery = deliveryEl ? deliveryEl.textContent.trim() : '';

                    products.push({ title, price, pricewl, sales, shopName, shopUrl, location, detailUrl, nid, imgUrl, isTmall, isAd, delivery });
                });

                return products;
            }
        """)

        return [
            Product(
                nid=p.get("nid", ""),
                title=p.get("title", ""),
                price=p.get("price", ""),
                price_wl=p.get("pricewl", ""),
                sales=p.get("sales", ""),
                shop_name=p.get("shopName", ""),
                shop_url=p.get("shopUrl", ""),
                location=p.get("location", ""),
                img_url=p.get("imgUrl", ""),
                detail_url=p.get("detailUrl", ""),
                is_tmall=p.get("isTmall", False),
                is_ad=p.get("isAd", False),
                delivery=p.get("delivery", ""),
            )
            for p in products_data
        ]

    async def search_all_pages(
        self,
        keyword: str,
        max_pages: int = 100,
        sort: str = "_coefp",
    ) -> list[Product]:
        """搜索多页商品

        Args:
            keyword: 搜索关键词
            max_pages: 最大页数 (淘宝最多100页)
            sort: 排序方式
        """
        all_products = []
        for page in range(1, max_pages + 1):
            products = await self.search(keyword, page_num=page, sort=sort)
            if not products:
                print(f"[END] 第{page}页无数据, 搜索结束")
                break
            all_products.extend(products)
            # 礼貌延迟, 避免被反爬
            await asyncio.sleep(2 + page % 3)
        return all_products

    def save_json(self, products: list[Product], filename: str):
        """保存为 JSON"""
        filepath = OUTPUT_DIR / filename
        data = [asdict(p) for p in products]
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"[SAVE] JSON: {filepath} ({len(products)} 条)")

    def save_csv(self, products: list[Product], filename: str):
        """保存为 CSV"""
        filepath = OUTPUT_DIR / filename
        fields = ["nid", "title", "price", "price_wl", "sales", "shop_name",
                   "location", "is_tmall", "is_ad", "delivery", "detail_url", "img_url"]
        with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            for p in products:
                writer.writerow(asdict(p))
        print(f"[SAVE] CSV: {filepath} ({len(products)} 条)")

    async def close(self):
        """关闭浏览器"""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()


# ============================================================
# 命令行入口
# ============================================================

async def main():
    import argparse

    parser = argparse.ArgumentParser(description="淘宝搜索商品爬虫")
    parser.add_argument("keyword", nargs="?", default="机械键盘", help="搜索关键词")
    parser.add_argument("-p", "--pages", type=int, default=1, help="搜索页数 (默认1)")
    parser.add_argument("-s", "--sort", default="_coefp",
                        choices=["_coefp", "sale-desc", "price-asc", "price-desc"],
                        help="排序方式")
    parser.add_argument("--headless", action="store_true", help="无头模式")
    parser.add_argument("-o", "--output", default="products.json", help="输出文件名")
    parser.add_argument("--csv", action="store_true", help="同时输出 CSV")

    args = parser.parse_args()

    crawler = TaobaoSearchCrawler(headless=args.headless)

    try:
        print("=" * 60)
        print("  淘宝搜索商品爬虫 v1.0")
        print("  数据来源: Ice.js SSR DOM 渲染")
        print("=" * 60)

        await crawler.init_browser()
        logged_in = await crawler.ensure_login()
        if not logged_in:
            print("[FAIL] 登录失败, 退出")
            return

        products = await crawler.search_all_pages(
            keyword=args.keyword,
            max_pages=args.pages,
            sort=args.sort,
        )

        if products:
            crawler.save_json(products, args.output)
            if args.csv:
                csv_name = args.output.replace(".json", ".csv")
                crawler.save_csv(products, csv_name)

            # 统计摘要
            prices = []
            for p in products:
                try:
                    prices.append(float(p.price))
                except (ValueError, TypeError):
                    pass
            if prices:
                print(f"\n[STATS] 共 {len(products)} 个商品")
                print(f"        价格区间: ¥{min(prices):.2f} ~ ¥{max(prices):.2f}")
                print(f"        平均价格: ¥{sum(prices)/len(prices):.2f}")
                tmall_count = sum(1 for p in products if p.is_tmall)
                print(f"        天猫店铺: {tmall_count} 个")
        else:
            print("[FAIL] 未提取到任何商品数据")

    finally:
        await crawler.close()


if __name__ == "__main__":
    asyncio.run(main())