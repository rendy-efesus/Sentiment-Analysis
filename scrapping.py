import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
from tqdm import tqdm

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
}

MOVIE_ID = "tt15398776"
BASE_URL = f"https://www.imdb.com/title/{MOVIE_ID}/reviews"

all_reviews = []

def scrape_page(url):
    response = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(response.text, "html.parser")

    review_containers = soup.find_all("div", class_="review-container")

    for container in review_containers:
        # ambil teks review
        text_div = container.find("div", class_="text")
        review_text = text_div.text.strip() if text_div else ""

        # ambil rating (tidak semua review punya rating)
        rating_span = container.find("span", class_="rating-other-user-rating")
        if rating_span:
            rating = rating_span.find("span").text
        else:
            rating = None

        all_reviews.append({
            "review": review_text,
            "rating": rating
        })

    # ambil paginationKey (ini pengganti tombol "See all")
    load_more = soup.find("div", class_="load-more-data")
    if load_more:
        return load_more.get("data-key")
    return None


pagination_key = None

for _ in tqdm(range(200)):  # 200 aman, bisa kamu kecilkan
    if pagination_key:
        url = BASE_URL + f"?paginationKey={pagination_key}"
    else:
        url = BASE_URL

    pagination_key = scrape_page(url)

    if not pagination_key:
        break

    time.sleep(1)  # etika scraping

print("Total review terkumpul:", len(all_reviews))

df = pd.DataFrame(all_reviews)
df.head()