"""
核心爬虫执行器 - Playwright 驱动贝壳网站爬取
"""
import asyncio
import json
import logging
import random
from typing import List, Optional
from datetime import datetime

from playwright.async_api import async_playwright, Browser, Page, BrowserContext

from src.domain.models.task import Task
from src.parsers import BeikeParser
from src.rotation import ProxyRotation
from src.failure_guard import FailureGuard
from src.infrastructure.config.settings import scraper_settings
from src.utils import generate_unique_key, generate_run_id

logger = logging.getLogger(__name__)

# 贝壳城市基础 URL 映射
BEIKE_CITY_URLS = {
    "bj": "https://bj.ke.com",
    "sh": "https://sh.ke.com",
    "gz": "https://gz.ke.com",
    "sz": "https://sz.ke.com",
    "cd": "https://cd.ke.com",
    "hz": "https://hz.ke.com",
    "wuhan": "https://wh.ke.com",
    "nanjing": "https://nj.ke.com",
    "tianjin": "https://tj.ke.com",
    "chongqing": "https://cq.ke.com",
    "suzhou": "https://su.ke.com",
    "xiamen": "https://xm.ke.com",
    "changsha": "https://cs.ke.com",
    "zhengzhou": "https://zz.ke.com",
    "dalian": "https://dl.ke.com",
    "shenyang": "https://sy.ke.com",
    "qingdao": "https://qd.ke.com",
    "xian": "https://xa.ke.com",
    "kunming": "https://km.ke.com",
    "hefei": "https://hf.ke.com",
    "foshan": "https://fs.ke.com",
    "dongguan": "https://dg.ke.com",
    "jinan": "https://jn.ke.com",
    "shijiazhuang": "https://sjz.ke.com",
    "fuzhou": "https://fz.ke.com",
    "nanning": "https://nn.ke.com",
}

# 房源类型路径映射
HOUSE_TYPE_PATHS = {
    "ershoufang": "/ershoufang",
    "xinfang": "/xinfang",
    "zufang": "/zufang",
}


class BeikeScraper:
    """贝壳爬虫"""

    def __init__(self):
        self._parser = BeikeParser()
        self._proxy_rotation = ProxyRotation()
        self._failure_guard = FailureGuard.get_instance()
        self._browser: Optional[Browser] = None

    async def _get_browser(self) -> Browser:
        """获取或创建浏览器实例"""
        if self._browser is None or not self._browser.is_connected():
            playwright = await async_playwright().start()
            launch_args = {
                "headless": scraper_settings.headless,
                "args": [
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-infobars",
                    "--window-size=1920,1080",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                    "--no-first-run",
                    "--no-default-browser-check",
                    "--disable-extensions",
                ],
            }

            proxy_url = self._proxy_rotation.get_proxy()
            if proxy_url:
                launch_args["proxy"] = {"server": proxy_url}

            self._browser = await playwright.chromium.launch(**launch_args)
            logger.info(f"Browser launched, headless={scraper_settings.headless}")
        return self._browser

    async def _create_context(self) -> BrowserContext:
        """创建浏览器上下文 - 加强反检测"""
        browser = await self._get_browser()
        context = await browser.new_context(
            user_agent=self._get_random_ua(),
            viewport={"width": 1920, "height": 1080},
            screen={"width": 1920, "height": 1080},
            locale="zh-CN",
            timezone_id="Asia/Shanghai",
            java_script_enabled=True,
            color_scheme="light",
            reduced_motion="no-preference",
        )
        # 隐藏自动化特征 - 全面反检测脚本
        await context.add_init_script("""
            // === 核心标志隐藏 ===
            // 1. webdriver
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            delete navigator.__proto__.webdriver;

            // 2. 隐藏 Playwright 自动化标记
            delete window.__playwright;
            delete window.__pw_manual;
            delete window.__PW_inspect;

            // 3. 伪装 chrome 对象（真实浏览器的完整结构）
            if (!window.chrome) {
                window.chrome = {};
            }
            window.chrome.runtime = {
                connect: function() {},
                sendMessage: function() {},
                onMessage: { addListener: function() {} },
            };
            window.chrome.loadTimes = function() { return {}; };
            window.chrome.csi = function() { return {}; };
            window.chrome.app = {
                isInstalled: false,
                InstallState: { DISABLED: 'disabled', INSTALLED: 'installed', NOT_INSTALLED: 'not_installed' },
                RunningState: { CANNOT_RUN: 'cannot_run', READY_TO_RUN: 'ready_to_run', RUNNING: 'running' },
                getDetails: function() { return null; },
                getIsInstalled: function() { return false; },
            };

            // === Navigator 属性伪装 ===
            // 4. 伪装 plugins（更真实的 MimeType）
            Object.defineProperty(navigator, 'plugins', {
                get: () => {
                    const plugins = [
                        Object.create(Plugin.prototype, {
                            name: { value: 'Chrome PDF Plugin' },
                            filename: { value: 'internal-pdf-viewer' },
                            description: { value: 'Portable Document Format' },
                            length: { value: 1 },
                            0: { value: { type: 'application/x-google-chrome-pdf', suffixes: 'pdf', description: 'Portable Document Format' } },
                        }),
                        Object.create(Plugin.prototype, {
                            name: { value: 'Chrome PDF Viewer' },
                            filename: { value: 'mhjfbmdgcfjbbpaeojofohoefgiehjai' },
                            description: { value: '' },
                            length: { value: 1 },
                            0: { value: { type: 'application/pdf', suffixes: 'pdf', description: '' } },
                        }),
                        Object.create(Plugin.prototype, {
                            name: { value: 'Native Client' },
                            filename: { value: 'internal-nacl-plugin' },
                            description: { value: '' },
                            length: { value: 2 },
                            0: { value: { type: 'application/x-nacl', suffixes: '', description: 'Native Client Executable' } },
                            1: { value: { type: 'application/x-pnacl', suffixes: '', description: 'Portable Native Client Executable' } },
                        }),
                    ];
                    plugins.refresh = function() {};
                    return plugins;
                },
            });

            // 5. mimeTypes
            Object.defineProperty(navigator, 'mimeTypes', {
                get: () => {
                    try { return navigator.plugins; } catch(e) { return []; }
                },
            });

            // 6. languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['zh-CN', 'zh', 'en-US', 'en']
            });

            // 7. hardwareConcurrency
            Object.defineProperty(navigator, 'hardwareConcurrency', {
                get: () => 8
            });

            // 8. deviceMemory
            Object.defineProperty(navigator, 'deviceMemory', {
                get: () => 8
            });

            // 9. connection
            if (navigator.connection === undefined) {
                Object.defineProperty(navigator, 'connection', {
                    get: () => ({ effectiveType: '4g', rtt: 50, downlink: 10, saveData: false })
                });
            }

            // 10. permissions
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );

            // === WebGL 指纹伪装 ===
            // 11. 伪装 WebGL renderer/vendor
            const getParameter = WebGLRenderingContext.prototype.getParameter;
            WebGLRenderingContext.prototype.getParameter = function(param) {
                if (param === 37445) return 'Intel Inc.';           // UNMASKED_VENDOR_WEBGL
                if (param === 37446) return 'Intel Iris OpenGL Engine'; // UNMASKED_RENDERER_WEBGL
                return getParameter.call(this, param);
            };
            // WebGL2
            if (typeof WebGL2RenderingContext !== 'undefined') {
                const getParameter2 = WebGL2RenderingContext.prototype.getParameter;
                WebGL2RenderingContext.prototype.getParameter = function(param) {
                    if (param === 37445) return 'Intel Inc.';
                    if (param === 37446) return 'Intel Iris OpenGL Engine';
                    return getParameter2.call(this, param);
                };
            }

            // === Canvas 指纹保护 ===
            // 12. 添加微小噪声到 Canvas，防止指纹唯一标识
            const origToDataURL = HTMLCanvasElement.prototype.toDataURL;
            HTMLCanvasElement.prototype.toDataURL = function(type) {
                // 只有特定大小的 canvas 才添加噪声（指纹检测常用的小 canvas）
                if (this.width <= 500 && this.height <= 500) {
                    const ctx = this.getContext('2d');
                    if (ctx) {
                        const imageData = ctx.getImageData(0, 0, Math.min(this.width, 1), Math.min(this.height, 1));
                        if (imageData.data.length > 0) {
                            imageData.data[0] = imageData.data[0] ^ 1; // 微小改动
                            ctx.putImageData(imageData, 0, 0);
                        }
                    }
                }
                return origToDataURL.apply(this, arguments);
            };

            // === Window/Screen 属性修复 ===
            // 13. 修复 outerWidth/outerHeight（headless 模式下这些值为 0）
            if (window.outerWidth === 0) {
                Object.defineProperty(window, 'outerWidth', { get: () => window.innerWidth });
            }
            if (window.outerHeight === 0) {
                Object.defineProperty(window, 'outerHeight', { get: () => window.innerHeight + 85 });
            }

            // 14. 修复 screen 属性
            Object.defineProperty(screen, 'colorDepth', { get: () => 24 });
            Object.defineProperty(screen, 'pixelDepth', { get: () => 24 });
            Object.defineProperty(screen, 'availWidth', { get: () => screen.width });
            Object.defineProperty(screen, 'availHeight', { get: () => screen.height - 40 });

            // === toString 检测修复 ===
            // 15. 修复 Function.prototype.toString 检测
            const originalToString = Function.prototype.toString;
            const customFunctions = new WeakSet();

            const hookedFunctions = [
                [navigator.permissions, 'query'],
                [WebGLRenderingContext.prototype, 'getParameter'],
            ];
            if (typeof WebGL2RenderingContext !== 'undefined') {
                hookedFunctions.push([WebGL2RenderingContext.prototype, 'getParameter']);
            }

            for (const [obj, prop] of hookedFunctions) {
                const original = obj[prop];
                obj[prop] = function() { return original.apply(this, arguments); };
                customFunctions.add(obj[prop]);
            }

            Function.prototype.toString = function() {
                if (customFunctions.has(this)) {
                    return `function ${this.name || ''}() { [native code] }`;
                }
                return originalToString.call(this);
            };

            // === iframe 检测修复 ===
            // 16. 修复 iframe contentWindow 检测
            const origContentWindow = Object.getOwnPropertyDescriptor(HTMLIFrameElement.prototype, 'contentWindow');
            if (origContentWindow) {
                Object.defineProperty(HTMLIFrameElement.prototype, 'contentWindow', {
                    get: function() {
                        const win = origContentWindow.get.call(this);
                        if (win) {
                            try {
                                delete win.__playwright;
                                delete win.__pw_manual;
                            } catch(e) {}
                        }
                        return win;
                    }
                });
            }

            // 17. 隐藏 CDP Runtime 特征
            delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
            delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
            delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;

            // 18. 修复 Notification 权限（headless 下默认 denied）
            if (Notification.permission === 'denied') {
                Object.defineProperty(Notification, 'permission', { get: () => 'default' });
            }
        """)

        # 优先使用数据库中配置的真实 cookie，否则用随机伪造的
        real_cookies = self._load_configured_cookies()
        if real_cookies:
            logger.info(f"Using {len(real_cookies)} configured cookies from settings")
            await context.add_cookies(real_cookies)
        else:
            logger.info("No configured cookies found, using random fake cookies")
            await context.add_cookies([
                {
                    "name": "lianjia_uuid",
                    "value": self._random_hex(32),
                    "domain": ".ke.com",
                    "path": "/",
                    "sameSite": "Lax",
                },
                {
                    "name": "lianjia_ssid",
                    "value": self._random_hex(16),
                    "domain": ".ke.com",
                    "path": "/",
                    "sameSite": "Lax",
                },
                {
                    "name": "lianjia_token",
                    "value": f"2.{self._random_hex(32)}",
                    "domain": ".ke.com",
                    "path": "/",
                    "sameSite": "Lax",
                },
                {
                    "name": "lianjia_web_sid",
                    "value": self._random_hex(16),
                    "domain": ".ke.com",
                    "path": "/",
                    "sameSite": "Lax",
                },
            ])

        return context

    def _load_configured_cookies(self) -> list:
        """从数据库加载用户配置的贝壳 cookie"""
        try:
            from src.infrastructure.persistence.sqlite_connection import get_connection
            conn = get_connection()
            row = conn.execute("SELECT value FROM settings WHERE key = 'beike_cookies'").fetchone()
            if row:
                cookies = json.loads(row[0])
                # 验证 cookie 格式，添加 Playwright 所需属性
                valid_cookies = []
                for c in cookies:
                    if isinstance(c, dict) and c.get("name") and c.get("value"):
                        cookie = {
                            "name": c["name"],
                            "value": c["value"],
                            "domain": c.get("domain", ".ke.com"),
                            "path": c.get("path", "/"),
                            "sameSite": c.get("sameSite", "Lax"),
                        }
                        # HTTPS cookie 需要 secure 标记
                        if c.get("secure"):
                            cookie["secure"] = True
                        valid_cookies.append(cookie)
                return valid_cookies
        except Exception as e:
            logger.warning(f"Failed to load configured cookies: {e}")
        return []

    def _random_hex(self, length: int) -> str:
        """生成随机十六进制字符串"""
        import secrets
        return secrets.token_hex(length // 2)

    def _get_random_ua(self) -> str:
        """随机 User-Agent - 2024/2025 主流浏览器版本"""
        uas = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.2 Safari/605.1.15",
        ]
        return random.choice(uas)

    async def scrape(self, task: Task, run_id: str = "") -> List[dict]:
        """执行爬取任务"""
        all_houses = []
        context = None

        try:
            context = await self._create_context()
            page = await context.new_page()

            # 支持多种房源类型
            house_types = task.house_type.split(",") if "," in task.house_type else [task.house_type]

            for ht in house_types:
                ht = ht.strip()
                houses = await self._scrape_house_type(page, task, ht, run_id)
                all_houses.extend(houses)

        except Exception as e:
            logger.error(f"Scraping failed for task {task.task_name}: {e}", exc_info=True)
            self._failure_guard.record_failure(task.id)
            raise
        finally:
            if context:
                try:
                    await context.close()
                except Exception:
                    pass

        return all_houses

    def _build_list_url(
        self, base_url: str, type_path: str, district_code: str,
        keyword: str, page_num: int
    ) -> str:
        """构建贝壳列表页 URL

        URL 格式:
          - 基础:   https://bj.ke.com/ershoufang/
          - 区域:   https://bj.ke.com/ershoufang/chaoyang/
          - 分页:   https://bj.ke.com/ershoufang/pg2/
          - 区域+分页: https://bj.ke.com/ershoufang/chaoyang/pg2/
          - 关键词: https://bj.ke.com/ershoufang/?kw=xxx  (查询参数，不触发登录)
          - 关键词+分页: https://bj.ke.com/ershoufang/pg2/?kw=xxx

        注意: 贝壳的 rs 路径格式（/ershoufang/rs关键词/）需要登录，
              所以这里使用 ?kw= 查询参数格式，配合客户端关键词过滤。
        """
        import urllib.parse

        path = f"{base_url}{type_path}"

        # 区域路径
        if district_code:
            path += f"/{district_code}"

        # 分页
        if page_num > 1:
            path += f"/pg{page_num}"

        # 确保路径以 / 结尾
        path += "/"

        # 去除多余的斜杠
        while "//" in path:
            path = path.replace("//", "/")

        # 替换协议后的双斜杠问题
        path = path.replace("https:/", "https://").replace("http:/", "http://")

        # 关键词搜索 - 使用 ?kw= 查询参数（不需要登录，配合客户端过滤使用）
        if keyword:
            path += f"?kw={urllib.parse.quote(keyword)}"

        return path

    async def _scrape_house_type(
        self, page: Page, task: Task, house_type: str, run_id: str
    ) -> List[dict]:
        """爬取特定类型的房源"""
        base_url = BEIKE_CITY_URLS.get(task.city_code, "https://bj.ke.com")
        type_path = HOUSE_TYPE_PATHS.get(house_type, "/ershoufang")

        logger.info(f"Task config: city={task.city_code}, base_url={base_url}, type={house_type}, "
                     f"district={task.district_code!r}, keyword={task.keyword!r}, max_pages={task.max_pages}")

        # 先访问城市首页建立 cookie，避免直接访问列表页被 403
        try:
            await page.set_extra_http_headers({
                "Referer": "https://www.ke.com/",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                "Sec-Ch-Ua": '"Not_A Brand";v="8", "Chromium";v="131", "Google Chrome";v="131"',
                "Sec-Ch-Ua-Mobile": "?0",
                "Sec-Ch-Ua-Platform": '"Windows"',
                "Sec-Fetch-Dest": "document",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Site": "none",
                "Sec-Fetch-User": "?1",
                "Upgrade-Insecure-Requests": "1",
            })
            resp = await page.goto(base_url, wait_until="networkidle", timeout=30000)
            status = resp.status if resp else "None"

            # 检测首页是否直接弹出 CAPTCHA
            if await self._is_blocked_page(page):
                logger.warning(f"Homepage blocked by CAPTCHA: {base_url}, title={await page.title()}")
                # 等待更长时间让 JS 执行
                await asyncio.sleep(random.uniform(8, 15))
                if await self._is_blocked_page(page):
                    logger.error("Still blocked after waiting on homepage")

            # 模拟人类在首页停留浏览
            await asyncio.sleep(random.uniform(3, 6))
            logger.info(f"Visited homepage: {base_url}, status={status}, title={await page.title()}")
        except Exception as e:
            logger.warning(f"Failed to visit homepage: {e}")

        all_houses = []
        max_pages = min(task.max_pages, scraper_settings.max_pages)
        blocked_recovery_count = 0  # 记录连续被封锁的次数

        for page_num in range(1, max_pages + 1):
            try:
                page_url = self._build_list_url(
                    base_url, type_path, task.district_code, task.keyword, page_num
                )
                logger.info(f"Scraping URL: {page_url}")

                # 第一页用 networkidle 确保动态内容完全加载，后续页用 domcontentloaded 加速
                if page_num == 1:
                    response = await self._navigate_first(page, page_url, wait="networkidle")
                else:
                    response = await self._navigate(page, page_url)
                await self._random_delay()

                # 诊断日志：页面基本信息
                actual_url = page.url
                page_title = await page.title()
                resp_status = response.status if response else "None"
                logger.info(f"Page loaded: status={resp_status}, title={page_title!r}, url={actual_url}")

                # 检测是否被反爬拦截
                if await self._is_blocked_page(page):
                    logger.error(f"Detected anti-bot block page (CAPTCHA/verification) at page {page_num}")
                    await self._save_debug_screenshot(page, run_id, f"blocked_p{page_num}")

                    # 尝试恢复：返回首页刷新 cookie，然后重试
                    if blocked_recovery_count < 2:
                        blocked_recovery_count += 1
                        logger.info(f"Attempting recovery {blocked_recovery_count}/2: visiting homepage to refresh cookies")
                        try:
                            await page.goto(base_url, wait_until="networkidle", timeout=30000)
                            await asyncio.sleep(random.uniform(5, 10))  # 更长等待模拟人类
                            logger.info(f"Homepage recovery complete, retrying page {page_num}")
                            # 重试当前页（page_num 不变，下一次循环继续）
                            continue
                        except Exception as recovery_err:
                            logger.warning(f"Recovery failed: {recovery_err}")

                    logger.error(f"Blocked after {blocked_recovery_count} recovery attempts. Stopping.")
                    break

                # 如果被封锁过但恢复了，重置计数
                if blocked_recovery_count > 0:
                    blocked_recovery_count = 0

                # 解析列表页
                houses = await self._parser.parse_list_page(page, house_type, base_url)

                if not houses:
                    logger.warning(f"No houses parsed from page {page_num}")
                    # 保存诊断信息
                    await self._save_debug_screenshot(page, run_id, f"empty_p{page_num}")
                    await self._log_page_diagnostics(page, page_num)
                    if page_num == 1:
                        logger.warning("First page returned no results, stopping to avoid wasted requests")
                    break

                # 爬取详情页（部分字段）
                for house in houses:
                    house["task_name"] = task.task_name
                    house["keyword"] = task.keyword
                    house["house_type"] = house_type
                    house["city_code"] = task.city_code
                    house["link_unique_key"] = generate_unique_key(house.get("link", ""))
                    house["crawl_time"] = datetime.now().isoformat()

                    # 关键词过滤（客户端过滤，因为贝壳的关键词搜索需要登录）
                    if not self._matches_keyword(house, task.keyword):
                        continue

                    # 筛选条件过滤
                    if self._matches_filters(house, task):
                        all_houses.append(house)

                matched_count = len([h for h in houses if self._matches_keyword(h, task.keyword) and self._matches_filters(h, task)])
                logger.info(f"Page {page_num}: found {len(houses)} houses, {matched_count} matched filters")

                # 翻页延迟 - 模拟人类点击下一页的间隔
                if page_num < max_pages:
                    await self._random_delay()

            except Exception as e:
                logger.error(f"Error scraping page {page_num}: {e}", exc_info=True)
                await self._save_debug_screenshot(page, run_id, f"error_p{page_num}")
                break

        return all_houses

    async def _is_blocked_page(self, page: Page) -> bool:
        """检测是否被反爬拦截（验证码页面等）"""
        try:
            title = (await page.title()).lower()
            url = page.url.lower()

            # 页面标题明确是验证页面（不是正常页面包含"验证"二字）
            strict_block_keywords = [
                "安全验证", "访问验证", "验证码", "verify", "captcha",
                "forbidden", "访问受限", "access denied", "sec",
            ]
            if any(kw in title for kw in strict_block_keywords):
                return True

            # URL 特征
            if "/verify/" in url or "/captcha/" in url or "/sec?" in url:
                return True

            # 检查页面内容是否有验证码元素
            captcha_selectors = [
                # 通用
                ".captcha", "#captcha", ".captcha-verify",
                "[class*='captcha-verify']", ".yoda-captcha",
                "#yodaCaptcha", ".slider-verify",
                # 贝壳/链家专用 CAPTCHA
                ".bk-captcha-holder", ".bk-captcha-btn",
                ".bk-captcha-ghost", ".image-code",
                "#captcha", "[class*='bk-captcha']",
                "[class*='captcha-box']", "[class*='captcha-holder']",
                # 贝壳验证页面 body class
                "body.sec",
            ]
            for sel in captcha_selectors:
                try:
                    el = await page.query_selector(sel)
                    if el:
                        return True
                except Exception:
                    pass

            # 检查是否被跳转到非目标页面（如跳转到登录页）
            if "login" in url and "ershoufang" not in url and "zufang" not in url and "xinfang" not in url:
                logger.warning(f"Redirected to login page: {url}")
                return True

        except Exception:
            pass
        return False

    async def _navigate_first(self, page: Page, url: str, wait: str = "networkidle"):
        """首遍导航 - 用更宽松的等待策略确保动态内容完全加载"""
        max_retries = 2
        for attempt in range(max_retries):
            try:
                referer = url.rsplit("/", 1)[0] + "/" if "/" in url else url
                await page.set_extra_http_headers({
                    "Referer": referer,
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
                    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                    "Sec-Fetch-Dest": "document",
                    "Sec-Fetch-Mode": "navigate",
                    "Sec-Fetch-Site": "same-site",
                    "Sec-Fetch-User": "?1",
                    "Upgrade-Insecure-Requests": "1",
                })

                response = await page.goto(url, wait_until=wait, timeout=45000)
                logger.info(f"First navigate: status={response.status if response else 'None'}, wait={wait}")

                if response and response.status in (403, 406):
                    logger.warning(f"Got {response.status} on first navigate, attempt {attempt+1}/{max_retries}")
                    await self._random_delay(long=True)
                    # 返回首页刷新
                    try:
                        base = url.split("/ershoufang")[0].split("/xinfang")[0].split("/zufang")[0]
                        await page.goto(base, wait_until="networkidle", timeout=20000)
                        await asyncio.sleep(random.uniform(5, 10))
                    except Exception:
                        pass
                    continue

                # 额外等待确保动态渲染完成
                await asyncio.sleep(random.uniform(3, 6))
                return response

            except Exception as e:
                if attempt < max_retries - 1:
                    logger.warning(f"First navigate failed (attempt {attempt+1}): {e}")
                    await self._random_delay(long=True)
                else:
                    raise

    async def _navigate(self, page: Page, url: str):
        """导航到页面 - 带重试和反检测，返回 response 对象"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                referer = url.rsplit("/", 1)[0] + "/" if "/" in url else url
                await page.set_extra_http_headers({
                    "Referer": referer,
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
                    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                    "Sec-Ch-Ua": '"Not_A Brand";v="8", "Chromium";v="131", "Google Chrome";v="131"',
                    "Sec-Ch-Ua-Mobile": "?0",
                    "Sec-Ch-Ua-Platform": '"Windows"',
                    "Sec-Fetch-Dest": "document",
                    "Sec-Fetch-Mode": "navigate",
                    "Sec-Fetch-Site": "same-site",
                    "Sec-Fetch-User": "?1",
                    "Upgrade-Insecure-Requests": "1",
                })

                # 先用 domcontentloaded 快速拿到初始响应
                response = await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                logger.info(f"Navigate response: status={response.status if response else 'None'}, url={url}")

                if response and response.status in (403, 406):
                    logger.warning(f"Got {response.status} for {url}, attempt {attempt+1}/{max_retries}")
                    if attempt < max_retries - 1:
                        await self._random_delay(long=True)
                        if attempt == 0:
                            try:
                                base = url.split("/ershoufang")[0].split("/xinfang")[0].split("/zufang")[0]
                                await page.goto(base, wait_until="networkidle", timeout=20000)
                                await self._random_delay(long=True)
                            except Exception:
                                pass
                        continue
                    else:
                        logger.error(f"Blocked after {max_retries} attempts for {url}")
                        raise Exception(f"Access blocked with status {response.status}")

                # 检查页面标题是否为 Forbidden 或 CAPTCHA
                title = await page.title()
                title_lower = title.lower()
                if "forbidden" in title_lower or "403" in title_lower or "captcha" in title_lower or "verify" in title_lower:
                    logger.warning(f"Suspicious page detected (title: {title}), attempt {attempt+1}/{max_retries}")
                    if attempt < max_retries - 1:
                        await self._random_delay(long=True)
                        # 返回首页刷新会话
                        try:
                            base = url.split("/ershoufang")[0].split("/xinfang")[0].split("/zufang")[0]
                            await page.goto(base, wait_until="networkidle", timeout=20000)
                            await asyncio.sleep(random.uniform(5, 10))
                        except Exception:
                            pass
                        continue
                    else:
                        raise Exception(f"Page blocked (title: {title})")

                # 等待网络空闲 - 确保动态内容加载完成
                try:
                    await page.wait_for_load_state("networkidle", timeout=15000)
                except Exception:
                    logger.debug("networkidle timeout, proceeding anyway")

                # 模拟人类阅读等待
                await asyncio.sleep(random.uniform(1, 3))

                # 模拟人类滚动浏览 - 随机滚动速度和位置
                try:
                    # 第一次滚动：随机位置（1/4 到 1/3）
                    scroll1 = random.uniform(0.2, 0.35)
                    await page.evaluate(f"window.scrollTo(0, document.body.scrollHeight * {scroll1})")
                    await asyncio.sleep(random.uniform(0.5, 1.5))
                    # 第二次滚动：随机位置（1/2 到 2/3）
                    scroll2 = random.uniform(0.5, 0.7)
                    await page.evaluate(f"window.scrollTo(0, document.body.scrollHeight * {scroll2})")
                    await asyncio.sleep(random.uniform(0.5, 1.5))
                    # 回到顶部
                    await page.evaluate("window.scrollTo(0, 0)")
                    await asyncio.sleep(random.uniform(0.3, 0.8))
                except Exception:
                    pass
                return response

            except Exception as e:
                if attempt < max_retries - 1:
                    logger.warning(f"Navigation failed (attempt {attempt+1}): {e}")
                    await self._random_delay(long=True)
                else:
                    raise

    async def _random_delay(self, long: bool = False):
        """随机延迟 - 模拟人类操作间隔"""
        if long:
            # 长延迟：遇到反爬时使用，5~12秒
            delay = random.uniform(5, 12)
        else:
            # 普通延迟：模拟人浏览页面的间隔，1~5秒
            delay = random.uniform(1, 5)
        logger.debug(f"Random delay: {delay:.1f}s")
        await asyncio.sleep(delay)

    def _matches_keyword(self, house: dict, keyword: str) -> bool:
        """检查房源是否匹配关键词（客户端过滤）

        由于贝壳的关键词搜索（rs路径）需要登录，这里使用客户端过滤：
        检查关键词是否出现在标题、小区名或地址中。
        如果没有设置关键词，则匹配所有房源。
        """
        if not keyword:
            return True

        keyword_lower = keyword.lower()
        searchable_fields = [
            house.get("title", ""),
            house.get("community", ""),
            house.get("address", ""),
            house.get("district", ""),
        ]
        return any(keyword_lower in field.lower() for field in searchable_fields if field)

    def _matches_filters(self, house: dict, task: Task) -> bool:
        """检查房源是否匹配筛选条件"""
        price = house.get("price")
        if price is not None:
            if task.min_price is not None and price < task.min_price:
                return False
            if task.max_price is not None and price > task.max_price:
                return False

        area = house.get("area")
        if area is not None:
            if task.min_area is not None and area < task.min_area:
                return False
            if task.max_area is not None and area > task.max_area:
                return False

        if task.rooms and house.get("rooms"):
            if task.rooms not in house.get("rooms", ""):
                return False

        if task.orientation and house.get("orientation"):
            if task.orientation not in house.get("orientation", ""):
                return False

        if task.floor_type and house.get("floor"):
            floor = house.get("floor", "").lower()
            if task.floor_type == "低" and "低" not in floor:
                return False
            if task.floor_type == "高" and "高" not in floor:
                return False
            if task.floor_type == "中" and "中" not in floor:
                return False

        if task.decoration and house.get("decoration"):
            if task.decoration not in house.get("decoration", ""):
                return False

        return True

    async def close(self):
        """关闭浏览器"""
        if self._browser and self._browser.is_connected():
            await self._browser.close()

    async def _save_debug_screenshot(self, page: Page, run_id: str, tag: str):
        """保存调试截图和HTML"""
        try:
            import os
            debug_dir = os.path.join("logs", "debug")
            os.makedirs(debug_dir, exist_ok=True)
            # 截图
            path = os.path.join(debug_dir, f"{run_id}_{tag}.png")
            await page.screenshot(path=path, full_page=False)
            logger.info(f"Debug screenshot saved: {path}")
            # 保存 HTML
            html_path = os.path.join(debug_dir, f"{run_id}_{tag}.html")
            content = await page.content()
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info(f"Debug HTML saved: {html_path}")
        except Exception as e:
            logger.warning(f"Failed to save debug info: {e}")

    async def _log_page_diagnostics(self, page: Page, page_num: int):
        """记录页面诊断信息，帮助排查解析失败原因"""
        try:
            # 检查关键选择器是否存在
            selectors_to_check = [
                ".sellListContent", ".listContent", ".content__list",
                ".clear.LOGVIEWDATA", ".LOGVIEWDATA",
                ".resultDes", ".total", ".noResult",
                ".captcha", "#captcha", ".verify",
                "li.clear", "ul li", "#fctlist",
                # 贝壳专用
                ".bk-captcha-holder", ".bk-captcha-btn",
                ".positionInfo", ".houseInfo", ".totalPrice", ".unitPrice",
            ]
            found_selectors = []
            for sel in selectors_to_check:
                try:
                    count = await page.evaluate(f'document.querySelectorAll("{sel}").length')
                    if count > 0:
                        found_selectors.append(f"{sel}({count})")
                except Exception:
                    pass

            logger.info(f"Page {page_num} selectors found: {found_selectors or 'NONE'}")

            # 获取页面文本预览
            try:
                body_text = await page.evaluate("() => document.body?.innerText?.substring(0, 500) || ''")
                logger.info(f"Page {page_num} body text preview: {body_text[:300]}")
            except Exception as e:
                logger.warning(f"Failed to get page text: {e}")

        except Exception as e:
            logger.warning(f"Page diagnostics failed: {e}")
