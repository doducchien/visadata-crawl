from playwright.async_api import async_playwright
from langchain_core.documents import Document
from typing import Optional
import asyncio
URL = "https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601#Overview"
SELECTOR = "div.container.warning-container"
async def fetch_content(
        source: str,
        selector: str,
        title: str,
        visa_type:str,
        subclass: int,
        click_texts: Optional[list[str]] = None
):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # tạm bật để test
        context = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/118.0.5993.70 Safari/537.36"
            ),
            viewport={"width": 1366, "height": 768},
            locale="en-US",
        )
        page = await context.new_page()

        await page.set_extra_http_headers({
            "Accept-Language": "en-US,en;q=0.9",
        })

        await page.goto(source, wait_until="networkidle")
        # chặn reload, redirect sang trang khác
        async def block_nav(route, request):
            if request.is_navigation_request() and request.frame == page.main_frame:
                print("Blocked navigation to:", request.url)
                await route.abort()
            else:
                await route.continue_()

        await page.route("**/*", block_nav)


        element = page.locator(selector)


        if click_texts is not None:
            for click_text in click_texts:
                await click_btn_text(element, click_text)
            await page.wait_for_timeout(1000)

        text = await element.inner_text()
        await browser.close()
        document = Document(
            metadata = {
                "source": source,
                "visa_type": visa_type,
                "subclass": subclass,
                "title": title
            },
            page_content = f"""Visa type: {visa_type}(subclass: {subclass})\nTitle: {title}\n\nContent: {text}"""
        )
        return document



async def click_btn_text(element, click_text: str):
    # selector linh hoạt hơn: không cần dấu cách cuối
    while True:
        buttons = element.locator(f'button:has-text("{click_text}")')
        count = await buttons.count()
        print("Còn ", count, " nút ", click_text)

        if count == 0:
            break

        # Click nút Show steps đầu tiên
        try:
            await buttons.first.click()
            await element.wait_for_timeout(500)  # cho nó animate/render xong
        except: pass