# WebGIS Kota Bogor — Laporan Progress & Handover

**Pengembang:** Riya Ratnasari (NPM: `065124028`)  
**Program Studi:** S1 Ilmu Komputer — FMIPA Universitas Pakuan  
**Referensi:** `SIG - #12 WebGIS` (`Sq_MNmF452Y`) & `P10 Sistem Informasi Geografis - WebGIS.pptx` (Slides 1–64, Hasil Akhir)  
**Status Keseluruhan:** **SELESAI 100% (Phase 1–5 terverifikasi lokal & live di GitHub Pages)**

---

## 1. Link Penting Hasil Akhir

| Komponen | URL / Lokasi |
|---|---|
| **Live WebGIS (GitHub Pages)** | `https://kenscenezz.github.io/webgis-bogor-monitoring/` |
| **GitHub Repository** | `https://github.com/Kenscenezz/webgis-bogor-monitoring` (`branch: main`) |
| **QGIS Project** | `C:\Users\Asus ROG\Documents\Semester 5\KOTA_BOGOR_WEBGIS\prak_webgis.qgz` |
| **Folder WebGIS** | `C:\Users\Asus ROG\Documents\Semester 5\KOTA_BOGOR_WEBGIS\webgis\` |
| **qgis2web Export Mentah** | `C:\Users\Asus ROG\Documents\Semester 5\KOTA_BOGOR_WEBGIS\qgis2web_export\` |
| **Wokwi Project — Titik 1 (Mulyaharja)** | `https://wokwi.com/projects/483582477663792129` |
| **Wokwi Project — Titik 2 (Ciluar)** | `https://wokwi.com/projects/483583300630567937` |
| **Wokwi Project — Titik 3 (Situgede)** | `https://wokwi.com/projects/483583903138244609` |

---

## 2. Titik Pemantauan & Konfigurasi ThingSpeak (Public Read-Only)

Pemilihan titik diambil dari `data/analysis/titik_potensial_video_union_distance.gpkg` (3.427 titik kandidat pada cakupan Kota Bogor seluas 12,5 km × 18,2 km; cabang `intersection` tetap disimpan di `data/analysis/` sebagai pembanding karena hanya mencakup 5,3 km × 6,0 km sehingga tidak cukup menampung tiga radius pemantauan 2.000 m yang terpisah). Ketiga titik terpilih berada di dalam batas administrasi `Kota Bogor` (`WADMKK = 'Kota Bogor'`), pada tiga kecamatan berbeda, jarak antar-titik ≥ 8.769 m, dan jarak terdekat ke jalan (`HubDist`) minimal:

| Titik | Lokasi | Koordinat (WGS 84) | Jarak Jalan | Suhu Target | Kelembaban Target | ThingSpeak Channel ID | Read API Key |
|---|---|---|---|---|---|---|---|
| **Titik 1** | Kel. Mulyaharja, Kec. Bogor Selatan | `-6.654252, 106.772471` | `0.26 m` | `23.50 °C` | `82 %` | `3622426` | `9GN0LR5IZQMNNSFN` |
| **Titik 2** | Kel. Ciluar, Kec. Bogor Utara | `-6.560175, 106.824212` | `2.24 m` | `27.50 °C` | `74 %` | `3622428` | `KJNK4E64DZ4CE1C3` |
| **Titik 3** | Kel. Situgede, Kec. Bogor Barat | `-6.554917, 106.745107` | `12.89 m` | `33.20 °C` | `64 %` | `3622429` | `UC8B8NOHD4QJN13C` |

> **Keamanan:** Write API Key ThingSpeak **tidak** dimasukkan ke `webgis/` maupun GitHub repository; Write API Key hanya disimpan secara lokal di `iot/wokwi/titik1..3/sketch.ino` dan di masing-masing project Wokwi.

---

## 3. Ringkasan Penyelesaian Langkah (Step 1–28)

### Phase 1 — Analisis Site-Selection di QGIS (`prak_webgis.qgz`)
- **Step 1–8** *(disiapkan sebelumnya)*: Source shapefiles (`data/source/`, termasuk `SUNGAI_AR_25K.shp` polygon), reprojection `EPSG:32748` (`data/utm/`), buffer positif (`pemukiman` 500 m, `pendidikan` 300 m, `kesehatan` 300 m) & negatif (`sungai` 250 m, `danau` 250 m, `relka` 200 m), `Difference`, `Centroids`, dan `Distance to Nearest Hub`.
- **Step 9–14** *(selesai & terverifikasi via PyQGIS 3.44.16 + `ogrinfo`)*:
  - `data/points/titik1.shp`, `titik2.shp`, `titik3.shp` (EPSG:4326, masing-masing 1 feature).
  - `data/points/titik_pemantauan.shp` (EPSG:4326, 3 features hasil merge).
  - `data/points/titik_pemantauan_koordinat.shp` (EPSG:4326, atribut bersih: `id_titik`, `nama`, `kelurahan`, `kecamatan`, `jarak_jln`, `suhu`, `kelembaban`, `xcoord`, `ycoord`, `foto`).
  - `data/points/titik_pemantauan_utm.shp` & `data/points/radius_pemantauan.shp` (EPSG:32748, buffer radius `2000 m`).
  - `data/points/administrasi_kota_bogor.shp` (EPSG:4326, 68 kelurahan `Kota Bogor`).
  - Foto stasiun di `foto/titik1_mulyaharja.png`, `foto/titik2_ciluar.png`, `foto/titik3_situgede.png`, terpasang melalui widget Attachment (`ExternalResource`, relative path) serta symbology categorized (admin 50%) dan graduated (suhu + label `°C`).

### Phase 2 — Ekspor Peta Web dengan qgis2web
- **Step 15**: Plugin `qgis2web` (5.0.0) & `QuickMapServices` (1.5.6) terpasang di QGIS; hasil ekspor tersimpan di `qgis2web_export/` beserta seluruh aset vendor Leaflet, data JS GeoJSON, dan foto stasiun.

### Phase 3 — Wokwi & ThingSpeak
- **Step 16–19**:
  - File CSV & NMEA 0183 checksum-verified tersimpan di `iot/csv/` dan `iot/nmea/`.
  - Tiga project Wokwi terpisah (`483582477663792129`, `483583300630567937`, `483583903138244609`) dikonfigurasi dan dijalankan satu per satu hingga mencetak `Sukses Update Chanel.` ke tiga channel ThingSpeak publik (`3622426`, `3622428`, `3622429`).

### Phase 4 & 5 — Integrasi WebGIS ("Hasil Akhir") & GitHub Pages
- **Step 20–27**:
  - `webgis/index.html`: Hero, sensor, 3 kartu Titik Pemantauan dengan foto lokal, koordinat live ThingSpeak, reverse-geocoding Nominatim aman, tombol Google Maps, peta lokasi Universitas Pakuan, dan footer atas nama Riya Ratnasari (`065124028`).
  - `webgis/maps.html` + `webgis/script.js` + `webgis/style.css` + `webgis/js/thingspeak-config.js`:
    - Peta Google Satellite default (plus Esri Satellite & OpenStreetMap pada Layer Control), 68 kelurahan `administrasi_kota_bogor`, 3 polygon `radius_pemantauan` berwarna dingin/normal/hangat (Biru/Hijau/Oranye) dengan label `°C` putih di tengah lingkaran yang diperbarui tiap 10 detik dari ThingSpeak.
    - Popup menampilkan nama titik, kelurahan, kecamatan, jarak ke jalan, suhu, kelembaban, koordinat, dan foto stasiun.
    - Panel statistik ("Lihat Statistik" / "Tutup Statistik") menampilkan jam live Indonesia, koordinat, tipe lokasi, alamat Nominatim, nilai live suhu & kelembaban, dan 6 iframe grafik ThingSpeak publik (suhu & kelembaban per titik).
  - `webgis/about.html`: Solo developer profile hanya atas nama **Riya Ratnasari (`065124028`)**.
- **Step 28**:
  - Audit rahasia & solo lulus (0 string instruktur, 0 Write API Key di `webgis/`, 0 nama mahasiswa lain).
  - Repo dipublikasikan ke `https://github.com/Kenscenezz/webgis-bogor-monitoring` dan diverifikasi live pada `https://kenscenezz.github.io/webgis-bogor-monitoring/` (`index.html`, `maps.html`, `about.html`, seluruh kartu, popup, statistik, dan 6 grafik ThingSpeak berjalan tanpa error JS).
