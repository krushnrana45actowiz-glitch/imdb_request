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
CREATE TABLE IF NOT EXISTS imdb_movies (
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
os.makedirs("movie_pages", exist_ok=True)
cursor.execute("SELECT url FROM imdb_urls_1 ORDER BY id ASC")

urls = cursor.fetchall()

for row in urls:
    url = row[0]
    headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://www.imdb.com/title/tt0068646/?ref_=chttp_t_2',
    'sec-ch-ua': '"Google Chrome";v="149", "Chromium";v="149", "Not)A;Brand";v="24"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36',
    'cookie': 'session-id=145-2232630-4496222; session-id-time=2082787201l; ubid-main=131-9178351-9069953; ad-oo=0; ci=eyJhZ2VTaWduYWwiOiJBRFVMVCIsImlzR2RwciI6ZmFsc2V9; aws-waf-token=a879ef80-bfb5-429f-b136-a66dc3f5feef:EQoAtxVJMlgAAAAA:npdN8lfkInS89/SR3tF/3k8UBk2cZdlDFQJMprvZdFyXOfDao2aNr02/SNndknpdOwDAyBKZGSKxMZT7vcMFPYnohWx7dYwgRhALaOgD3M4TeMynfiu2Buaf+KwtlQ6iQPE+zWW3kSANelEfSmR2BTqD7MKpOXdBmsXJwcmpIwTtfhTtdHiSYRwZmGTkpR/7dRtlOhq324T46O1BVEFelTW4B/9r0vt2IWk4W0q6f2br2yKgVZHD2Dbze8iijiIVna+7qw==; session-token=7wnLDkgcZBeyhig1AT/R6pXmKS7u7hwhNkzITAvI8aSxuoWGC/K61MkB8x0iDKMP+yuiOYHu6A/DfLf5iyKgfHC6yQvYVUMaNqLHCeZXaq00NB4jgeH/Y7FdMtOr8ZAQpPvEpSS4J9RWPiH5Enmpjfy3xzDEkvmfxYd3plVZoaXTkJPioL0sZcA0ZRMqvp9abUXN/357l++7nHBjXUmWN6nFaOYPqElx; csm-hit=tb:BXD7QB0ANSWZK78NPGFK+s-QDBDTEYG0G73VC73S7H9|1782815235379&t:1782815235379&adb:adblk_no',
    }

    response = requests.get(
        url,
        headers=headers,
        impersonate="chrome136"
    )

    if response.status_code == 200:
        selector = Selector(response.text)
        movie_id = url.split("/title/")[1].split("/")[0]

        with open(f"movie_pages/{movie_id}.html", "w", encoding="utf-8") as f:
            f.write(response.text)

        title = selector.xpath('//h1[@data-testid="hero__pageTitle"]/span/text()').get()

        year = selector.xpath(
            '//h1[@data-testid="hero__pageTitle"]/following-sibling::ul/li[1]/a/text()'
        ).get()

        certificate = selector.xpath(
            '//h1[@data-testid="hero__pageTitle"]/following-sibling::ul/li[2]/a/text()'
        ).get()

        runtime = selector.xpath(
            '//h1[@data-testid="hero__pageTitle"]/following-sibling::ul/li[3]/text()'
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
        INSERT INTO imdb_movies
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