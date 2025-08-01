import asyncio
import pandas as pd
from playwright.async_api import async_playwright

async def scroll_page(page):
    previous_height = 0
    while True:
        await page.mouse.wheel(0, 3000)
        await page.wait_for_timeout(2000)
        current_height = await page.evaluate("document.body.scrollHeight")
        if current_height == previous_height:
            break
        previous_height = current_height

async def scrape_internshala():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto("https://internshala.com/internships", timeout=60000)
        
        print("🔄 Scrolling to load internships...")
        await scroll_page(page)
        await page.wait_for_timeout(4000)

        cards = await page.query_selector_all(".individual_internship")
        print(f"✅ Found {len(cards)} internships.")

        internships = []

        for idx, card in enumerate(cards):
            try:
                title_el = await card.query_selector("h3.job-internship-name a.job-title-href")
                company_el = await card.query_selector("p.company-name")
                stipend_el = await card.query_selector("span.stipend")
                duration_el = await card.query_selector("div.row-1-item:nth-of-type(3) span")
                posted_el = await card.query_selector("div.status-inactive span")
                location_els = await card.query_selector_all("div.locations span a")

                title = await title_el.inner_text() if title_el else "N/A"
                company = await company_el.inner_text() if company_el else "N/A"
                stipend = await stipend_el.inner_text() if stipend_el else "N/A"
                duration = await duration_el.inner_text() if duration_el else "N/A"
                posted = await posted_el.inner_text() if posted_el else "N/A"
                locations = [await loc.inner_text() for loc in location_els]
                location = ", ".join(locations) if locations else "N/A"

                internships.append({
                    "Title": title,
                    "Company": company,
                    "Location": location,
                    "Stipend": stipend,
                    "Duration": duration,
                    "Posted": posted
                })

                print(f"✅ [{idx+1}] {title} at {company} ({location})")

            except Exception as e:
                print(f"⚠️ Skipping internship {idx+1} due to: {e}")
                continue

        await browser.close()

        if internships:
            df = pd.DataFrame(internships)
            df.to_excel("internshala_internships.xlsx", index=False)
            print("🎉 Exported to 'internshala_internships.xlsx'")
        else:
            print("❌ No data scraped.")

asyncio.run(scrape_internshala())
