from curl_cffi import requests
from parsel import Selector
import json
import jmespath
import mysql.connector


def save_urls_to_db(urls):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",      
        database="imdb"          
    )

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS imdb_urls_2 (
            id INT AUTO_INCREMENT PRIMARY KEY,
            url VARCHAR(500) UNIQUE
        )
    """)

    query = """
        INSERT IGNORE INTO imdb_urls_2 (url)
        VALUES (%s)
    """

    data = [(url,) for url in urls]

    cursor.executemany(query, data)

    conn.commit()

    print(f"{cursor.rowcount} URLs inserted.")

    cursor.close()
    conn.close()

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'sec-ch-ua': '"Google Chrome";v="149", "Chromium";v="149", "Not)A;Brand";v="24"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36',
    'cookie': 'session-id=145-2232630-4496222; session-id-time=2082787201l; ubid-main=131-9178351-9069953; ad-oo=0; ci=eyJhZ2VTaWduYWwiOiJBRFVMVCIsImlzR2RwciI6ZmFsc2V9; aws-waf-token=a879ef80-bfb5-429f-b136-a66dc3f5feef:EQoAqIo5MWoLAAAA:Xw9gx6gwFDDX7oypsfoTfib47SOoS8aeYmIaeTqFuFmqWrCDPMekBVP2J8ossIyCObwxorTEkdpKSLzNp3zSr7lY5SYD1glF0hyEcqGp2pJikL6Qgf6bTHBYKX4d94yLZWd1n9WauRnm/5802y60pSgjreCGUy1p90qVcDkWDbKCy7ZvE8fd6+3wTsk0P98fiZ2ftGc1vzeAZt3kVYmtZPAVaHFzSAb1BVUW/fyew8w2rc+wyvXyNcukQv6tv2GFGErLtA==; session-token=sB9CefDGvU07cSYbsy0TDxk3Sn6y8a50EGE0n20os8TqDpRxtArQRF8VRVhrErZEY9xfsbJ/1PEAo+hrCwnT02vlXxb9ld0kCw8Zyp3OgiGy7910nKXFFLGe1uDytwXzTdxgzbUCb1hgyCTqjnYTVqREYxY8WWGJChtnmOuN+CuwzQpZoSjmCwCwWd1o0X5PybMnCEf7hnkzS9tKrZo8UGBQWruGKaWN; csm-hit=tb:s-DA7BXNS216K022Z0AXHH|1782807608818&t:1782807609714&adb:adblk_no',
}

response = requests.get('https://www.imdb.com/chart/toptv/', impersonate="chrome120", headers=headers)

if response.status_code == 200:
    print("sucess")
    html_data = Selector(response.text)
    script_data = html_data.xpath("//script[contains(@type,'application/ld+json')]//text()").get()
    json_data = json.loads(script_data)
    with open("data.json", "w", encoding="utf-8") as f:
         json.dump(json.loads(script_data), f, indent=4, ensure_ascii=False)

    url = jmespath.search("itemListElement[*].item.url",json_data)
    urls = [
        f"{url}?ref_=chttp_t_{i}"
        for i, url in enumerate(url, start=1)
    ]
    save_urls_to_db(urls)

    print(urls)
    print(len(url))

else:
    print(response.status_code)