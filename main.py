import requests
from bs4 import BeautifulSoup
import time

def search_detik(query, num_pages=3):
    """
    Mencari artikel di Detik.com berdasarkan kata kunci dan mengumpulkan data dari beberapa halaman.

    Args:
        query (str): Kata kunci pencarian.
        num_pages (int): Jumlah halaman hasil pencarian yang akan diambil.

    Returns:
        list: List of dictionaries, each containing article information.
    """
    articles_data = []
    base_url = "https://www.detik.com/search/searchall"

    for page in range(1, num_pages + 1):
        url = f"{base_url}?query={query}&page={page}"
        print(f"Mengambil data dari: {url}")

        try:
            response = requests.get(url, timeout=10) # Tambahkan timeout
            response.raise_for_status() # Cek jika ada HTTP error
        except requests.exceptions.RequestException as e:
            print(f"Error saat mengambil halaman {url}: {e}")
            continue # Lanjutkan ke halaman berikutnya jika ada error

        soup = BeautifulSoup(response.content, 'html.parser')

        # Temukan semua elemen artikel di halaman
        # Berdasarkan HTML yang diberikan, setiap artikel berada dalam tag <article class="list-content__item">
        articles = soup.find_all('article', class_='list-content__item')

        if not articles:
            print(f"Tidak ada artikel ditemukan di halaman {page}. Menghentikan pencarian.")
            break # Hentikan jika tidak ada artikel ditemukan di halaman ini

        for article in articles:
            title = ""
            image_link = ""
            publication_time = ""
            article_url = ""

            # Ekstrak Judul (di dalam h3 class="media__title")
            title_tag = article.find('h3', class_='media__title')
            if title_tag:
                # Judul ada di dalam tag <a> di dalam h3
                title_link_tag = title_tag.find('a')
                if title_link_tag:
                    title = title_link_tag.get_text(strip=True)
                    article_url = title_link_tag.get('href')


            # Ekstrak Link Gambar Utama (di dalam img di dalam span class="ratiobox")
            image_tag = article.find('span', class_='ratiobox')
            if image_tag:
                 img = image_tag.find('img')
                 if img and img.get('src'):
                     image_link = img.get('src')
                 elif img and img.get('data-src'): # Beberapa gambar menggunakan data-src
                      image_link = img.get('data-src')


            # Ekstrak Waktu Publikasi (di dalam span dengan atribut d-time)
            time_tag = article.find('span', {'d-time': True})
            if time_tag:
                publication_time = time_tag.get('title', time_tag.get_text(strip=True)) # Gunakan title jika ada, fallback ke teks

            body_text = ''
            # Tambahkan langkah untuk mengambil body text jika URL artikel tersedia
            if article_url:
                try:
                    article_response = requests.get(article_url, timeout=10)
                    article_response.raise_for_status()
                    article_soup = BeautifulSoup(article_response.content, 'html.parser')

                    # Cari elemen yang berisi body text artikel.
                    # Ini bisa sangat bervariasi tergantung struktur HTML situs.
                    # Beberapa kemungkinan umum:
                    # - div dengan class tertentu (misalnya 'detail__body-text', 'content')
                    # - p tags dalam container utama
                    # Anda mungkin perlu memeriksa HTML dari beberapa artikel untuk menemukan pola yang tepat.

                    # Contoh umum untuk Detik: body text sering ada di dalam div dengan class 'detail__body-text'
                    body_container = article_soup.find('div', class_='detail__body-text')
                    if body_container:
                        # Mengambil teks dari semua paragraf di dalam container
                        paragraphs = body_container.find_all('p')
                        body_text = "\n".join([p.get_text(strip=True) for p in paragraphs])

                    # Jika tidak ditemukan container spesifik, coba cari semua paragraf dalam body utama
                    if not body_text:
                        body_paragraphs = article_soup.select('body p') # Mencari semua p dalam body
                        body_text = "\n".join([p.get_text(strip=True) for p in body_paragraphs])

                except requests.exceptions.RequestException as e:
                    print(f"Error saat mengambil body text dari {article_url}: {e}")

            articles_data.append({
                'title': title,
                'article_url': article_url,
                'image_link': image_link,
                'publication_time': publication_time,
                'body_text': body_text
            })

        # Beri jeda sebelum mengambil halaman berikutnya untuk menghindari banned IP
        time.sleep(2) # Jeda 2 detik

    return articles_data

# Bagian utama script
if __name__ == "__main__":
    search_query = input("Masukkan kata kunci pencarian: ")
    if not search_query:
        print("Kata kunci tidak boleh kosong.")
    else:
        print(f"Mencari artikel dengan kata kunci: '{search_query}'")
        articles = search_detik(search_query)

        if articles:
            print(f"\nDitemukan {len(articles)} artikel:")
            for i, article in enumerate(articles):
                print(f"--- Artikel {i+1} ---")
                print(f"Judul: {article['title']}")
                print(f"URL: {article['article_url']}")
                print(f"Gambar: {article['image_link']}")
                print(f"Waktu Publikasi: {article['publication_time']}")
                print(f"Body Text: {article['body_text'][:200]}...") # Tampilkan sebagian kecil body text
                print("-" * 20)
        else:
            print("Tidak ada artikel yang ditemukan untuk kata kunci ini.")
