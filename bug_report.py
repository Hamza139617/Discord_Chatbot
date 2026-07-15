from playwright.async_api import async_playwright





async def create_report(html):

    """
    Helper function for creating the bug report
    """

    async with async_playwright() as p:

        browser = await p.chromium.launch()

        page = await browser.new_page()

        await page.set_content(html)

        await page.pdf(
            path="bug_report.pdf",
            format="A4",
            print_background=True
        )

        