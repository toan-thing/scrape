from typing import Dict, List
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
import json





def category_name(url: str) -> str:
    return urlparse(url).path.split("/")[-1].replace(".html", "")

def extract_brand_urls(url: str):    
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "lxml")

    urls = set()

    for a in soup.select(".block-filter-brands .list-brand a"):
        href = a.get("href")
        if href:
            urls.add(href.strip())

    return sorted(urls)


def step1(category_urls: list[str]):
    result1 = {}
    
    for category_url in category_urls:
        category = category_name(category_url)
        brand_urls = extract_brand_urls(category_url)
        result1[category] = brand_urls
    
    return result1





def brand_name(url: str) -> str:
    return urlparse(url).path.split("/")[-1].replace(".html", "")

def click_show_more(page):
    while True:
        btn = page.locator("a.btn-show-more")
        if btn.count() == 0:
            break

        try:
            btn.first.scroll_into_view_if_needed()
            page.wait_for_timeout(500)
            btn.first.click()
            page.wait_for_timeout(5000)
        except:
            break

def phone_urls(page):
    try:
        page.wait_for_selector("a.product__link", timeout=10000)

        urls = page.locator("a.product__link").evaluate_all(
            "els => els.map(e => e.href)"
        )

        return list(set(urls))
    except:
        print("No products found")
        return []

def extract_product_urls(page, url: str):
    brand = brand_name(url)
    try:
        print("Crawling: ", brand)
        page.goto(url, timeout=60000)
        page.wait_for_timeout(3000)
        click_show_more(page)
        urls = phone_urls(page)
        return urls
    except Exception as e:
        print("FAILED: ", brand, e)
        return []


def step2(browser, brand_urls: list[str]):
    result2 = {}
    
    for brand_url in brand_urls:
        page = browser.new_page()
        brand = brand_name(brand_url)
        product_urls = extract_product_urls(page, brand_url)
        result2[brand] = product_urls

        page.close()
    return result2










if __name__ == "__main__":
    toan = [
        "https://cellphones.com.vn/mobile.html",
        "https://cellphones.com.vn/tablet.html",
        "https://cellphones.com.vn/laptop.html",
        "https://cellphones.com.vn/thiet-bi-am-thanh.html",
        "https://cellphones.com.vn/thiet-bi-am-thanh/micro-thu-am.html",
        "https://cellphones.com.vn/do-choi-cong-nghe.html",
        "https://cellphones.com.vn/phu-kien/camera.html",
        "https://cellphones.com.vn/do-gia-dung.html",
        "https://cellphones.com.vn/nha-thong-minh/suc-khoe-lam-dep.html",
        "https://cellphones.com.vn/phu-kien.html",
        "https://cellphones.com.vn/may-tinh-de-ban.html",
        "https://cellphones.com.vn/man-hinh.html",
        "https://cellphones.com.vn/may-in.html",
        "https://cellphones.com.vn/tivi.html",
        "https://cellphones.com.vn/dien-may.html",
    ]
    
    result = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for category, brands in step1(toan).items():
            result[category] = step2(browser, brands)

        browser.close()

    with open("result12.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)