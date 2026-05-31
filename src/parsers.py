"""
贝壳页面/API 响应解析器 - 提取房源结构化数据
"""
import re
import logging
from typing import List, Optional

from playwright.async_api import Page

logger = logging.getLogger(__name__)


class BeikeParser:
    """贝壳页面解析器"""

    async def parse_list_page(self, page: Page, house_type: str = "ershoufang", base_url: str = "https://bj.ke.com") -> List[dict]:
        """解析列表页"""
        houses = []

        try:
            if house_type == "ershoufang":
                houses = await self._parse_ershoufang_list(page, base_url)
            elif house_type == "xinfang":
                houses = await self._parse_xinfang_list(page, base_url)
            elif house_type == "zufang":
                houses = await self._parse_zufang_list(page, base_url)
            else:
                houses = await self._parse_ershoufang_list(page, base_url)

        except Exception as e:
            logger.error(f"Parse list page failed: {e}")

        # DOM 解析失败时，尝试从 HTML 正则提取
        if not houses:
            logger.warning("DOM parsing returned no results, trying HTML regex fallback")
            try:
                html = await page.content()
                houses = self._parse_html_fallback(html, house_type, base_url)
                if houses:
                    logger.info(f"HTML regex fallback found {len(houses)} houses")
            except Exception as e:
                logger.error(f"HTML regex fallback also failed: {e}")

        return houses

    async def _parse_ershoufang_list(self, page: Page, base_url: str = "https://bj.ke.com") -> List[dict]:
        """解析二手房列表页"""
        houses = []

        # 等待列表加载 - 多种选择器策略
        list_loaded = False
        selectors_to_try = [
            (".sellListContent", 10000),
            (".listContent", 5000),
            ("ul[id='fctlist']", 5000),
            (".listContent ul", 5000),
            (".ershoufangList", 3000),
        ]

        for selector, timeout in selectors_to_try:
            try:
                await page.wait_for_selector(selector, timeout=timeout)
                logger.info(f"Found list container with selector: {selector}")
                list_loaded = True
                break
            except Exception:
                continue

        if not list_loaded:
            logger.warning("No list container found with any selector, checking page content")
            # 尝试检查是否是空结果页
            try:
                no_result = await page.query_selector(".noResult, .no-result, [class*='noResult']")
                if no_result:
                    logger.info("Page shows no results (empty result page)")
                    return houses
            except Exception:
                pass

            # 最后尝试：获取页面文本来判断情况
            try:
                body_text = await page.evaluate("() => document.body?.innerText?.substring(0, 500) || ''")
                logger.warning(f"Page content preview: {body_text[:300]}")
            except Exception:
                pass
            return houses

        # 提取房源卡片 - 多种选择器策略（适配贝壳新版HTML结构）
        item_selectors = [
            ".sellListContent li.clear",
            ".sellListContent .clear.LOGVIEWDATA.LOGclickData",
            ".sellListContent .clear.LOGVIEWDATA",
            ".listContent .clear",
            "ul[id='fctlist'] li.clear",
            ".sellListContent li",
            ".listContent li",
        ]

        items = []
        for sel in item_selectors:
            items = await page.query_selector_all(sel)
            if items:
                logger.info(f"Found {len(items)} items with selector: {sel}")
                break

        if not items:
            logger.warning("No house items found with any item selector")
            # 诊断：列出页面中所有 li 元素数量
            try:
                all_li = await page.query_selector_all("li")
                all_div = await page.query_selector_all("div")
                logger.info(f"Page has {len(all_li)} <li> elements, {len(all_div)} <div> elements")
            except Exception:
                pass
            return houses

        for item in items:
            try:
                house = await self._extract_ershoufang_item(item, page, base_url)
                if house and house.get("title"):
                    houses.append(house)
            except Exception as e:
                logger.debug(f"Failed to parse item: {e}")
                continue

        return houses

    async def _extract_ershoufang_item(self, item, page: Page, base_url: str = "https://bj.ke.com") -> Optional[dict]:
        """提取单个二手房信息"""
        house = {}

        # 标题
        title_el = await item.query_selector(".title a")
        if title_el:
            house["title"] = await title_el.inner_text()
            link = await title_el.get_attribute("href")
            house["link"] = self._normalize_url(link, base_url) if link else ""

        # 位置信息 - 适配贝壳新版结构
        # 新版: <div class="positionInfo"><a href="...">小区名</a></div>
        # 旧版: 纯文本 "区域-小区"
        position_info = await item.query_selector(".positionInfo")
        if position_info:
            position_text = await position_info.inner_text()
            parts = position_text.split("-") if position_text else []
            if len(parts) >= 2:
                house["district"] = parts[0].strip()
                house["community"] = parts[1].strip() if len(parts) > 1 else ""
            else:
                # 新版结构：positionInfo 里只有小区名，从 .flood 或其他地方获取区域
                house["community"] = position_text.strip() if position_text else ""
                # 尝试从 positionInfo 内的 a 标签获取小区名
                pos_link = await position_info.query_selector("a")
                if pos_link:
                    house["community"] = (await pos_link.inner_text()).strip()
                    # 从链接中提取区域（如 /xiaoqu/xxx/ 可能没有区域信息）
                    pos_href = await pos_link.get_attribute("href")
                    if pos_href and "xiaoqu" in pos_href:
                        house["community_url"] = self._normalize_url(pos_href, base_url)

        # 房屋信息 (户型/面积/朝向/装修/楼层等)
        house_info = await item.query_selector(".houseInfo")
        if house_info:
            info_text = await house_info.inner_text()
            self._parse_house_info(info_text, house)

        # 关注/发布信息
        follow_info = await item.query_selector(".followInfo")
        if follow_info:
            follow_text = await follow_info.inner_text()
            house["follow_info"] = follow_text.strip()

        # 标签
        tag_el = await item.query_selector(".tag")
        if tag_el:
            tag_text = await tag_el.inner_text()
            house["tags"] = tag_text.strip()

        # 总价
        total_price = await item.query_selector(".totalPrice span")
        if total_price:
            price_text = await total_price.inner_text()
            house["price"] = self._parse_price(price_text)
            house["price_display"] = f"{house.get('price', '')}万"

        # 单价
        unit_price = await item.query_selector(".unitPrice span")
        if unit_price:
            unit_text = await unit_price.inner_text()
            house["unit_price"] = self._parse_unit_price(unit_text)
            house["unit_price_display"] = unit_text.strip()

        # 图片
        img_el = await item.query_selector(".img img")
        if img_el:
            house["image_url"] = await img_el.get_attribute("data-original") or await img_el.get_attribute("src") or ""

        return house

    async def _parse_xinfang_list(self, page: Page, base_url: str = "https://bj.ke.com") -> List[dict]:
        """解析新房列表页"""
        houses = []

        try:
            await page.wait_for_selector(".list-wrap", timeout=10000)
        except Exception:
            return houses

        items = await page.query_selector_all(".list-wrap .key-list .item")
        for item in items:
            try:
                house = {}
                title_el = await item.query_selector(".name span")
                if title_el:
                    house["title"] = await title_el.inner_text()

                link_el = await item.query_selector("a")
                if link_el:
                    link = await link_el.get_attribute("href")
                    house["link"] = self._normalize_url(link, base_url) if link else ""

                position_el = await item.query_selector(".position span")
                if position_el:
                    house["district"] = (await position_el.inner_text()).strip()

                price_el = await item.query_selector(".price span")
                if price_el:
                    price_text = await price_el.inner_text()
                    house["price"] = self._parse_price(price_text)
                    house["price_display"] = price_text.strip()

                # 图片
                img_el = await item.query_selector("img")
                if img_el:
                    house["image_url"] = (
                        await img_el.get_attribute("data-original")
                        or await img_el.get_attribute("src")
                        or ""
                    )

                house["house_type"] = "xinfang"

                if house.get("title"):
                    houses.append(house)
            except Exception as e:
                logger.debug(f"Failed to parse xinfang item: {e}")
                continue

        return houses

    async def _parse_zufang_list(self, page: Page, base_url: str = "https://bj.ke.com") -> List[dict]:
        """解析租房列表页"""
        houses = []

        try:
            await page.wait_for_selector(".content__list", timeout=10000)
        except Exception:
            return houses

        items = await page.query_selector_all(".content__list--item")
        for item in items:
            try:
                house = {}

                title_el = await item.query_selector(".content__list--item--aside p")
                if title_el:
                    house["title"] = (await title_el.inner_text()).strip()

                link_el = await item.query_selector(".content__list--item--aside")
                if link_el:
                    link = await link_el.get_attribute("href")
                    if link:
                        house["link"] = self._normalize_url(link, base_url)

                # 房屋信息
                info_el = await item.query_selector(".content__list--item--des")
                if info_el:
                    info_text = await info_el.inner_text()
                    parts = [p.strip() for p in info_text.split("/") if p.strip()]
                    if len(parts) >= 2:
                        house["district"] = parts[0]
                        house["community"] = parts[1] if len(parts) > 1 else ""
                    if len(parts) >= 3:
                        self._parse_house_info("/".join(parts[2:]), house)

                # 价格
                price_el = await item.query_selector(".content__list--item-price em")
                if price_el:
                    price_text = await price_el.inner_text()
                    house["price"] = self._parse_price(price_text)
                    house["price_display"] = f"{house.get('price', '')}元/月"

                # 图片
                img_el = await item.query_selector(".content__list--item--aside img")
                if img_el:
                    house["image_url"] = (
                        await img_el.get_attribute("data-original")
                        or await img_el.get_attribute("src")
                        or ""
                    )

                house["house_type"] = "zufang"

                if house.get("title"):
                    houses.append(house)
            except Exception as e:
                logger.debug(f"Failed to parse zufang item: {e}")
                continue

        return houses

    def _parse_house_info(self, info_text: str, house: dict):
        """解析房屋信息字符串"""
        if not info_text:
            return

        # 户型: X室Y厅
        rooms_match = re.search(r'(\d+室\d+厅)', info_text)
        if rooms_match:
            house["rooms"] = rooms_match.group(1)

        # 面积: XXX平米 / XXX㎡
        area_match = re.search(r'([\d.]+)\s*(平米|㎡|平)', info_text)
        if area_match:
            house["area"] = float(area_match.group(1))

        # 朝向
        orientation_patterns = ["南", "北", "东", "西", "东南", "西南", "东北", "西北", "南北"]
        for p in orientation_patterns:
            if p in info_text and "朝向" not in house:
                house["orientation"] = p
                break

        # 装修
        decoration_patterns = ["毛坯", "简装", "精装", "豪装", "其他"]
        for p in decoration_patterns:
            if p in info_text and "decoration" not in house:
                house["decoration"] = p
                break

        # 楼层
        floor_match = re.search(r'([\d]+层|低楼层|中楼层|高楼层)', info_text)
        if floor_match:
            house["floor"] = floor_match.group(1)

    def _parse_price(self, text: str) -> Optional[float]:
        """解析价格文本为数字"""
        if not text:
            return None
        text = text.strip()
        # 去除非数字字符，保留小数点和负号
        text = re.sub(r'[^\d.]', '', text)
        try:
            return float(text) if text else None
        except ValueError:
            return None

    def _parse_unit_price(self, text: str) -> Optional[float]:
        """解析单价文本"""
        if not text:
            return None
        # 提取数字
        match = re.search(r'([\d,]+)', text)
        if match:
            num_str = match.group(1).replace(",", "")
            try:
                return float(num_str)
            except ValueError:
                pass
        return None

    def _normalize_url(self, url: str, base_url: str = "https://bj.ke.com") -> str:
        """规范化 URL，使用对应城市域名"""
        if not url:
            return ""
        if url.startswith("//"):
            return f"https:{url}"
        if url.startswith("/"):
            return f"{base_url}{url}"
        return url

    def _parse_html_fallback(self, html: str, house_type: str, base_url: str) -> List[dict]:
        """HTML 正则表达式备用解析 - 当 DOM 选择器全部失败时使用"""
        houses = []

        if house_type == "ershoufang":
            # 新版贝壳: <li class="clear"> ... </li>
            # 用 sellListContent 定位列表区域，再逐个提取 li.clear
            list_match = re.search(r'<ul class="sellListContent"[^>]*>(.*?)</ul>', html, re.DOTALL)
            if list_match:
                list_html = list_match.group(1)
                # 匹配每个 li.clear 项
                items = re.findall(r'<li class="clear">(.*?)</li>', list_html, re.DOTALL)
                for item_html in items:
                    house = self._extract_house_from_html(item_html, base_url)
                    if house and house.get("title"):
                        houses.append(house)

            # 备用：匹配任何包含 ershoufang 链接的 li
            if not houses:
                item_pattern2 = re.compile(
                    r'<li[^>]*>(.*?href="([^"]*ershoufang[^"]*)".*?)</li>',
                    re.DOTALL
                )
                items2 = item_pattern2.findall(html)
                for match_text, link in items2:
                    house = self._extract_house_from_html(match_text, base_url)
                    if house and house.get("title"):
                        house["link"] = self._normalize_url(link, base_url)
                        houses.append(house)

        elif house_type == "zufang":
            # 匹配租房列表
            item_pattern = re.compile(
                r'<div[^>]*class="[^"]*content__list--item[^"]*"[^>]*>(.*?)</div>\s*</div>',
                re.DOTALL
            )
            for match in item_pattern.finditer(html):
                item_html = match.group(1)
                house = {}
                # 提取链接
                link_match = re.search(r'href="(/zufang/[^"]*)"', item_html)
                if link_match:
                    house["link"] = self._normalize_url(link_match.group(1), base_url)
                # 提取标题
                title_match = re.search(r'<a[^>]*title="([^"]*)"', item_html)
                if title_match:
                    house["title"] = title_match.group(1)
                # 提取价格
                price_match = re.search(r'<em[^>]*>(\d+)</em>', item_html)
                if price_match:
                    house["price"] = float(price_match.group(1))
                    house["price_display"] = f"{house['price']}元/月"
                if house.get("title"):
                    houses.append(house)

        return houses

    def _extract_house_from_html(self, html: str, base_url: str) -> dict:
        """从 HTML 片段中提取房源信息"""
        house = {}

        # 标题 - 适配新版: <div class="title"><a class="VIEWDATA CLICKDATA ..." href="..." title="...">标题</a>
        title_match = re.search(r'class="title"[^>]*>\s*<a[^>]*>(.*?)</a>', html, re.DOTALL)
        if title_match:
            house["title"] = re.sub(r'<[^>]+>', '', title_match.group(1)).strip()

        # 链接 - 从 title 区域的 a 标签获取
        link_match = re.search(r'class="title"[^>]*>\s*<a[^>]*href="([^"]*)"', html)
        if link_match:
            house["link"] = self._normalize_url(link_match.group(1), base_url)

        # 如果 title 区域没找到链接，从其他 a 标签找
        if not house.get("link"):
            link_match2 = re.search(r'href="([^"]*ershoufang/\d+[^"]*)"', html)
            if link_match2:
                house["link"] = self._normalize_url(link_match2.group(1), base_url)

        # 位置信息 - 新版: <div class="positionInfo"><a href="...">小区名</a></div>
        position_match = re.search(r'class="positionInfo"[^>]*>(.*?)</div>', html, re.DOTALL)
        if position_match:
            pos_text = re.sub(r'<[^>]+>', '', position_match.group(1)).strip()
            parts = pos_text.split("-")
            if len(parts) >= 2:
                house["district"] = parts[0].strip()
                house["community"] = parts[1].strip()
            elif pos_text:
                house["community"] = pos_text.strip()

        # 房屋信息
        info_match = re.search(r'class="houseInfo"[^>]*>(.*?)</div>', html, re.DOTALL)
        if info_match:
            info_text = re.sub(r'<[^>]+>', '', info_match.group(1)).strip()
            self._parse_house_info(info_text, house)

        # 总价 - 适配新版: class="totalPrice totalPrice2"><span class=""> 159</span><i>万</i>
        price_match = re.search(r'class="totalPrice[^"]*"[^>]*>.*?<span[^>]*>\s*([\d.]+)\s*</span>', html, re.DOTALL)
        if price_match:
            house["price"] = float(price_match.group(1))
            house["price_display"] = f"{house['price']}万"

        # 单价 - 适配新版: <div class="unitPrice" data-hid="..."><span>17,967元/平</span>
        unit_match = re.search(r'class="unitPrice[^"]*"[^>]*>.*?<span[^>]*>(.*?)</span>', html, re.DOTALL)
        if unit_match:
            unit_text = re.sub(r'<[^>]+>', '', unit_match.group(1)).strip()
            house["unit_price"] = self._parse_unit_price(unit_text)
            house["unit_price_display"] = unit_text

        # 标签
        tag_match = re.search(r'class="tag"[^>]*>(.*?)</div>', html, re.DOTALL)
        if tag_match:
            tag_text = re.sub(r'<[^>]+>', '', tag_match.group(1)).strip()
            house["tags"] = tag_text

        # 图片 - 优先 data-original（懒加载），然后 src
        img_match = re.search(r'data-original="([^"]*\.(?:jpg|png|jpeg|webp)[^"]*)"', html, re.IGNORECASE)
        if img_match:
            house["image_url"] = img_match.group(1)
        else:
            img_match2 = re.search(r'<img[^>]+src="([^"]*\.(?:jpg|png|jpeg|webp)[^"]*)"', html, re.IGNORECASE)
            if img_match2:
                house["image_url"] = img_match2.group(1)

        return house
