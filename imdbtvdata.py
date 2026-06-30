import mysql.connector
from parsel import Selector
from curl_cffi import requests
import os

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="actowiz",
    database="imdb"
)

cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS imdbTv (
    id INT AUTO_INCREMENT PRIMARY KEY,
    url VARCHAR(255),
    title VARCHAR(255),
    year VARCHAR(10),
    certificate VARCHAR(20),
    runtime VARCHAR(20),
    imdb_rating VARCHAR(10),
    rating_count VARCHAR(20),
    popularity VARCHAR(20)
)
""")

conn.commit()

cursor.execute("SELECT url FROM imdb_urls_2 ORDER BY id ASC")

urls = cursor.fetchall()
os.makedirs("tv_pages", exist_ok=True)

for row in urls:
    url = row[0]
    headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://www.imdb.com/title/tt0903747/?ref_=chttvtp_t_1',
    'sec-ch-ua': '"Google Chrome";v="149", "Chromium";v="149", "Not)A;Brand";v="24"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36',
    'cookie': 'session-id=145-2232630-4496222; session-id-time=2082787201l; ubid-main=131-9178351-9069953; ad-oo=0; ci=eyJhZ2VTaWduYWwiOiJBRFVMVCIsImlzR2RwciI6ZmFsc2V9; session-token=HGPa/S4tGxMIYFCmuIv99vhHfdm6YkktWRDzanMeWWCZNmZkxq84SxVIVAV+/Jta3uInc6cePD0Smm/rwWePc62P/y3NxuKa0bVepHjIcbNtTLRBW+IIRc+p0SYJRmoAadpdyFKC5gTzvSuftl5+Fg6pxIWJxIV6GoQ36U/ZXYRy1O3UWT+avlzzQmQdrpTrwlTCYxL79xMtNJTMe5nlmVGx+Gsye0SR; csm-hit=tb:Y9V0RT9KCJC3M3DDFG9G+s-CM69P0DQMT524QXHDPT0|1782815090429&t:1782815090429&adb:adblk_no; aws-waf-token=a879ef80-bfb5-429f-b136-a66dc3f5feef:EQoAgsxJNUUAAAAA:5sSGDFVqr/WxkZ96JuVIK6UykohB1VnMol35X3JIAQ55b34kUepqN3zF2dDQ+4IiXKEP9yP60zz8Tx8WunzEkxnL4IO2xwigPBf9Z3U2RD2SY1NPSkh+dJnRIzr+0XQ2R3cjwQFDe/0Ai937pHoOZiKPDZIX9YMFiTd6E3ujQ1dhDRE9Zcxbhx8SCD58P+DXRhfIXjbKcjdFgzLz3hJMoPLEiTJhCwpLQ5LJ+gudKpzQ4ds5ZmwiyP0FyAvAnXGNIsBw4w==',
    }
    response = requests.get(
        url,
        headers=headers,
        impersonate="chrome136"
    )

    if response.status_code == 200:
        movie_id = url.split("/title/")[1].split("/")[0]

        with open(f"tv_pages/{movie_id}.html", "w", encoding="utf-8") as f:
            f.write(response.text)
        selector = Selector(response.text)

        title = selector.xpath('//h1[@data-testid="hero__pageTitle"]/span/text()').get()

        certificate=selector.xpath( '//a[contains(@href,"parentalguide")]/text()').get()
        
        year = selector.xpath(
            '//h1[@data-testid="hero__pageTitle"]/following-sibling::ul/li[2]/a/text()'
        ).get()

        runtime = selector.xpath(
        '//li[@data-testid="title-techspec_runtime"]//div[@class="ipc-metadata-list-item__content-container"]//span/text()'
        ).get()

        imdb_rating = selector.xpath(
            '//div[@data-testid="hero-rating-bar__aggregate-rating__score"]/span[1]/text()'
        ).get()

        rating_count = selector.xpath(
            '//div[@data-testid="hero-rating-bar__aggregate-rating__score"]/following-sibling::div/text()'
        ).get()

        popularity = selector.xpath(
            '//div[@data-testid="hero-rating-bar__popularity__score"]/text()'
        ).get()

    
        cursor.execute("""
        INSERT INTO imdbTv
        (url, title, year, certificate, runtime, imdb_rating, rating_count, popularity)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            url,
            title,
            year,
            certificate,
            runtime,
            imdb_rating,
            rating_count,
            popularity
        ))

        conn.commit()

        print("Saved:", title)
    else:
        print(response.status_code)
        print(f"Failed: {url}")

cursor.close()
conn.close()