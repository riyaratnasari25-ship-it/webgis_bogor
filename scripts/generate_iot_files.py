import csv
import json
import os
import urllib.request
from osgeo import ogr

ogr.UseExceptions()

ROOT = r"C:\Users\Asus ROG\Documents\Semester 5\KOTA_BOGOR_WEBGIS"
POINTS_SHP = os.path.join(ROOT, "data", "points", "titik_pemantauan_koordinat.shp")
IOT_DIR = os.path.join(ROOT, "iot")
CSV_DIR = os.path.join(IOT_DIR, "csv")
NMEA_DIR = os.path.join(IOT_DIR, "nmea")
WOKWI_DIR = os.path.join(IOT_DIR, "wokwi")

P10_BASE = "https://raw.githubusercontent.com/MAROON-LABKOM/script-praktikum/master/sistem-informasi-geografis/praktikum-p10-2024"


def nmea_checksum(body):
    csum = 0
    for ch in body:
        csum ^= ord(ch)
    return f"{csum:02X}"


def dd_to_nmea_lat(lat):
    hemi = "N" if lat >= 0 else "S"
    val = abs(lat)
    deg = int(val)
    mins = (val - deg) * 60.0
    return f"{deg:02d}{mins:07.4f}", hemi


def dd_to_nmea_lon(lon):
    hemi = "E" if lon >= 0 else "W"
    val = abs(lon)
    deg = int(val)
    mins = (val - deg) * 60.0
    return f"{deg:03d}{mins:07.4f}", hemi


def nmea_to_dd(dm_str, hemi, is_lon=False):
    split_idx = 3 if is_lon else 2
    deg = int(dm_str[:split_idx])
    mins = float(dm_str[split_idx:])
    dd = deg + mins / 60.0
    if hemi in ("S", "W"):
        dd = -dd
    return dd


def make_sentences(lat, lon, count=9):
    # Tiny realistic GPS jitter (~1-2 m) around exact point, matching 9-step loop
    offsets = [
        (0.0, 0.0),
        (0.000010, 0.000012),
        (-0.000008, 0.000015),
        (-0.000014, -0.000009),
        (0.000011, -0.000013),
        (0.000006, 0.000008),
        (-0.000005, -0.000011),
        (0.000009, -0.000004),
        (0.0, 0.0),
    ]
    sentences = []
    for idx in range(count):
        dlat, dlon = offsets[idx % len(offsets)]
        lat_s, lat_h = dd_to_nmea_lat(lat + dlat)
        lon_s, lon_h = dd_to_nmea_lon(lon + dlon)
        t_str = f"12313{idx + 1}.906"

        gga_body = f"GPGGA,{t_str},{lat_s},{lat_h},{lon_s},{lon_h},1,12,1.0,250.0,M,0.0,M,,"
        gsa_body = "GPGSA,A,3,01,02,03,04,05,06,07,08,09,10,11,12,1.0,1.0,1.0"
        rmc_body = f"GPRMC,{t_str},A,{lat_s},{lat_h},{lon_s},{lon_h},0.5,000.0,161226,000.0,W"

        sentences.append(f"${gga_body}*{nmea_checksum(gga_body)}")
        sentences.append(f"${gsa_body}*{nmea_checksum(gsa_body)}")
        sentences.append(f"${rmc_body}*{nmea_checksum(rmc_body)}")
    return sentences


def fetch_text(url):
    req = urllib.request.Request(url, headers={"User-Agent": "KotaBogorWebGIS/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def main():
    for d in [CSV_DIR, NMEA_DIR, WOKWI_DIR]:
        os.makedirs(d, exist_ok=True)

    # Fetch official P10 templates once
    base_sketch = fetch_text(f"{P10_BASE}/sketch.ino")
    base_chip_c = fetch_text(f"{P10_BASE}/gps-neo-6m.chip.c")
    base_chip_json = fetch_text(f"{P10_BASE}/gps-neo-6m.chip.json")
    base_diagram = fetch_text(f"{P10_BASE}/diagram.json")
    base_libs = fetch_text(f"{P10_BASE}/libraries.txt")

    ds = ogr.Open(POINTS_SHP)
    lyr = ds.GetLayer(0)

    points = []
    for feat in lyr:
        points.append(
            {
                "id": int(feat.GetField("id_titik")),
                "nama": feat.GetField("nama"),
                "kelurahan": feat.GetField("kelurahan"),
                "kecamatan": feat.GetField("kecamatan"),
                "suhu": float(feat.GetField("suhu")),
                "kelembaban": int(feat.GetField("kelembaban")),
                "lon": float(feat.GetField("xcoord")),
                "lat": float(feat.GetField("ycoord")),
            }
        )

    for pt in points:
        tid = pt["id"]
        tag = f"titik{tid}"

        # 1. CSV
        csv_path = os.path.join(CSV_DIR, f"{tag}.csv")
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["nama", "kelurahan", "kecamatan", "latitude", "longitude", "suhu_target", "kelembaban_target"])
            w.writerow([pt["nama"], pt["kelurahan"], pt["kecamatan"], f"{pt['lat']:.6f}", f"{pt['lon']:.6f}", f"{pt['suhu']:.2f}", pt["kelembaban"]])

        # 2. NMEA
        sentences = make_sentences(pt["lat"], pt["lon"], count=9)
        nmea_path = os.path.join(NMEA_DIR, f"{tag}.nmea")
        with open(nmea_path, "w", encoding="utf-8") as f:
            for s in sentences:
                f.write(s + "\n")

        # 3. Verify every NMEA sentence checksum & decoded coordinates
        for s in sentences:
            assert s.startswith("$") and "*" in s, f"Bad NMEA format: {s}"
            body, cksum = s[1:].split("*")
            assert nmea_checksum(body) == cksum, f"Checksum mismatch: {s}"
            parts = body.split(",")
            if parts[0] == "GPGGA":
                d_lat = nmea_to_dd(parts[2], parts[3], is_lon=False)
                d_lon = nmea_to_dd(parts[4], parts[5], is_lon=True)
                assert abs(d_lat - pt["lat"]) < 0.0002, f"Lat mismatch {d_lat} vs {pt['lat']}"
                assert abs(d_lon - pt["lon"]) < 0.0002, f"Lon mismatch {d_lon} vs {pt['lon']}"
            elif parts[0] == "GPRMC":
                d_lat = nmea_to_dd(parts[3], parts[4], is_lon=False)
                d_lon = nmea_to_dd(parts[5], parts[6], is_lon=True)
                assert abs(d_lat - pt["lat"]) < 0.0002, f"Lat mismatch {d_lat} vs {pt['lat']}"
                assert abs(d_lon - pt["lon"]) < 0.0002, f"Lon mismatch {d_lon} vs {pt['lon']}"

        # 4. Build Wokwi bundle folder
        wdir = os.path.join(WOKWI_DIR, tag)
        os.makedirs(wdir, exist_ok=True)

        # Replace placeholder channel ID/key with clear Titik-specific instructions
        sketch = base_sketch.replace(
            "unsigned long myChannelNumber = XXXXXXX;",
            f"// {pt['nama']} ({pt['kelurahan']}, {pt['kecamatan']}) - Target DHT22: {pt['suhu']:.1f} C, {pt['kelembaban']}%\n"
            f"unsigned long myChannelNumber = 0000000; // TODO: Ganti dengan Channel ID ThingSpeak Titik {tid}",
        ).replace(
            'const char * myWriteAPIKey = "XXXXXXXXXXXXXXXX";',
            f'const char * myWriteAPIKey = "ISI_WRITE_API_KEY_TITIK_{tid}"; // TODO: Ganti dengan Write API Key Titik {tid}',
        )
        with open(os.path.join(wdir, "sketch.ino"), "w", encoding="utf-8") as f:
            f.write(sketch)

        # Embed exact NMEA sentences in gps-neo-6m.chip.c
        c_array_lines = "\n".join(f'"{s}\\r\\n",' for s in sentences)
        start_marker = "const char gps_tx_data[][80] = {"
        end_marker = "};"
        s_idx = base_chip_c.index(start_marker)
        e_idx = base_chip_c.index(end_marker, s_idx)
        chip_c = (
            base_chip_c[: s_idx + len(start_marker)]
            + "\n"
            + c_array_lines
            + "\n"
            + base_chip_c[e_idx:]
        )
        with open(os.path.join(wdir, "gps-neo-6m.chip.c"), "w", encoding="utf-8") as f:
            f.write(chip_c)

        with open(os.path.join(wdir, "gps-neo-6m.chip.json"), "w", encoding="utf-8") as f:
            f.write(base_chip_json)

        # Also customize DHT22 initial attributes in diagram.json so Wokwi starts with distinct temp/hum!
        diag_obj = json.loads(base_diagram)
        for part in diag_obj.get("parts", []):
            if part.get("type") == "wokwi-dht22":
                part["attrs"] = {
                    "temperature": f"{pt['suhu']:.1f}",
                    "humidity": f"{pt['kelembaban']}",
                }
        with open(os.path.join(wdir, "diagram.json"), "w", encoding="utf-8") as f:
            json.dump(diag_obj, f, indent=2)

        with open(os.path.join(wdir, "libraries.txt"), "w", encoding="utf-8") as f:
            f.write(base_libs)

        print(f"Generated & verified {tag}: {len(sentences)} NMEA sentences, lat={pt['lat']:.6f}, lon={pt['lon']:.6f}")


if __name__ == "__main__":
    main()
