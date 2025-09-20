#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Image scraping utility for sportsperson classifier.
Updated for Selenium 4+, working with current Google Images selectors.
"""

import time
import requests
import io
import hashlib
import os
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By


def persist_image(folder_path: str, url: str):
    """Download and save an image from URL to a target folder."""
    try:
        image_content = requests.get(url, timeout=10).content
    except Exception as e:
        print(f"ERROR - Could not download {url} - {e}")
        return

    try:
        image_file = io.BytesIO(image_content)
        image = Image.open(image_file).convert("RGB")
        file_path = os.path.join(folder_path, hashlib.sha1(image_content).hexdigest()[:10] + ".jpg")
        with open(file_path, "wb") as f:
            image.save(f, "JPEG", quality=85)
        print(f"SUCCESS - saved {url} - as {file_path}")
    except Exception as e:
        print(f"ERROR - Could not save {url} - {e}")


def fetch_image_urls(query: str, max_links_to_fetch: int, wd, sleep_between_interactions: float = 1.0):
    """Scroll Google Images and collect image URLs (robust for 2025 layout)."""

    def scroll_to_end(driver):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(sleep_between_interactions)

    search_url = f"https://www.google.com/search?tbm=isch&q={query}"
    wd.get(search_url)
    image_urls = set()
    results_start = 0

    while len(image_urls) < max_links_to_fetch:
        scroll_to_end(wd)

        # Get all <img> tags on the page
        thumbnails = wd.find_elements(By.TAG_NAME, "img")
        number_results = len(thumbnails)
        print(f"Found: {number_results} images on page. Extracting links from {results_start}:{number_results}")

        for img in thumbnails[results_start:number_results]:
            try:
                src = img.get_attribute("src")
                # Only pick http/https images (skip base64 placeholders)
                if src and src.startswith("http"):
                    image_urls.add(src)
                if len(image_urls) >= max_links_to_fetch:
                    print(f"Found {len(image_urls)} image links, done!")
                    return image_urls
            except Exception:
                continue

        results_start = number_results

        # Optional: click "Load more" button if present
        try:
            load_more = wd.find_element(By.CSS_SELECTOR, ".mye4qd")
            wd.execute_script("arguments[0].click();", load_more)
            time.sleep(sleep_between_interactions)
        except:
            pass  # No more load more button

    return image_urls


def search_and_download(search_term: str, driver_path: str, target_path='./datasets', number_images=50):
    """Main entry: search term → download images into datasets/<search_term>."""
    target_folder = os.path.join(target_path, "_".join(search_term.lower().split(" ")))
    if not os.path.exists(target_folder):
        os.makedirs(target_folder)

    service = Service(driver_path)
    options = webdriver.ChromeOptions()
    # options.add_argument("--headless")  # Optional: run Chrome in headless mode
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    # Add user-agent to avoid blocking
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                         "AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/115.0.5790.102 Safari/537.36")

    with webdriver.Chrome(service=service, options=options) as wd:
        res = fetch_image_urls(search_term, number_images, wd=wd, sleep_between_interactions=1)
    for elem in res:
        persist_image(target_folder, elem)


# --- Run scraper ---
if __name__ == "__main__":
    # Absolute path to your chromedriver.exe
    driver_path = r"C:\Drivers\chromedriver-win64\chromedriver.exe"

    # Put multiple names if needed
    query_list = ["Ranbir kapoor hair"]
    for q in query_list:
        search_and_download(q, driver_path)
