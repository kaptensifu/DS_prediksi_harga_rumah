import requests
from bs4 import BeautifulSoup
import csv

# Konfigurasi scraping
BASE_URL = 'https://www.properti123.com/properti-jual?free_text=yogyakarta&listing_type=SALE&property_type=rumah&page='
MAX_PAGES = 100  # Batasan halaman yang akan di-scrape

# List untuk menampung semua data
all_results = []

print(f"Memulai scraping hingga {MAX_PAGES} halaman...")

for page_num in range(1, MAX_PAGES + 1):
    url = f'{BASE_URL}{page_num}'
        
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status() # Akan memicu error untuk status kode yang tidak sukses

        soup = BeautifulSoup(response.content, 'html.parser')
        daftar_rumah = soup.find_all('li', class_='listing-item')

        if not daftar_rumah:
            print("Tidak ada listing ditemukan di halaman ini. Menghentikan scraping.")
            break

        for rumah in daftar_rumah:
            try:
                # Menggunakan `.get_text()` untuk mengambil teks dan `.strip()` untuk membersihkan spasi
                harga = rumah.find('span', class_='price').get_text(strip=True) if rumah.find('span', class_='price') else "N/A"
                id_rumah = rumah.find('span', class_='category').get_text(strip=True) if rumah.find('span', class_='category') else "N/A"
                judul = rumah.find('span', class_='title').get_text(strip=True) if rumah.find('span', class_='title') else "N/A"
                lokasi = rumah.find('span', class_='location').get_text(strip=True) if rumah.find('span', class_='location') else "N/A"
                
                # Mengambil teks dari elemen yang berisi ikon, perlu penanganan khusus
                # Luas tanah
                luas_tanah_elem = rumah.find('div', class_='area')
                if luas_tanah_elem:
                    luas_span = luas_tanah_elem.find_all('span')[-1]  # ambil span terakhir
                    luas_tanah = luas_span.get_text(strip=True)  # "80m2"
                else:
                    luas_tanah = "N/A"

                # Kamar tidur
                kamar_tidur_elem = rumah.find('div', class_='bedroom')
                if kamar_tidur_elem:
                    kamar_tidur = kamar_tidur_elem.find_all('span')[-1].get_text(strip=True)
                else:
                    kamar_tidur = "N/A"

                # Kamar mandi
                kamar_mandi_elem = rumah.find('div', class_='bathroom')
                if kamar_mandi_elem:
                    kamar_mandi = kamar_mandi_elem.find_all('span')[-1].get_text(strip=True)
                else:
                    kamar_mandi = "N/A"

                # Menambahkan data ke list `all_results`
                all_results.append({
                    'id': id_rumah,
                    'judul': judul,
                    'harga': harga,
                    'lokasi': lokasi,
                    'luas_tanah': luas_tanah,
                    'kamar_tidur': kamar_tidur,
                    'kamar_mandi': kamar_mandi
                })
            except Exception as e:
                print(f"Error saat mengurai data di halaman {page_num}: {e}")
                continue # Lanjutkan ke listing berikutnya jika ada error

    except requests.exceptions.RequestException as e:
        print(f"Gagal mengambil halaman {page_num}: {e}")
        break  # Hentikan scraping jika gagal mengambil halaman

print(f"\nScraping selesai. Total {len(all_results)} data berhasil dikumpulkan.")

# Menyimpan data ke file CSV
if all_results:
    keys = all_results[0].keys()
    with open('data_rumah_properti123.csv', 'w', newline='', encoding='utf-8') as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(all_results)
    print("Data berhasil disimpan ke file 'data_rumah_properti123.csv'.")
else:
    print("Tidak ada data yang berhasil dikumpulkan untuk disimpan.")