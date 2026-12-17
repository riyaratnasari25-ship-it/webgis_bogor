import os
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS_DIR = os.path.join(ROOT, "screenshots")
OUT_PDF = os.path.join(ROOT, "065124028_Riya Ratnasari_GAB A_PresensiSIGP10.pdf")


def scaled_image(path, max_w, max_h):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing screenshot: {path}")
    with PILImage.open(path) as im:
        w, h = im.size
    ratio = min(max_w / w, max_h / h)
    return Image(path, width=w * ratio, height=h * ratio)


def img_frame(path, max_w, max_h):
    img = scaled_image(path, max_w=max_w, max_h=max_h)
    box = Table([[img]], colWidths=[img.drawWidth + 2])
    box.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#9ca3af")),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                ("LEFTPADDING", (0, 0), (-1, -1), 1),
                ("RIGHTPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    box.hAlign = "LEFT"
    return box


def section_block(heading, paths, text, max_w, max_h, styles):
    items = [Paragraph(heading, styles["SubHead"]), Spacer(1, 2 * mm)]
    for idx, p in enumerate(paths):
        items.append(img_frame(p, max_w=max_w, max_h=max_h))
        items.append(Spacer(1, 2.5 * mm if idx == len(paths) - 1 else 3 * mm))
    items.append(Paragraph(text, styles["Body"]))
    items.append(Spacer(1, 6 * mm))
    return KeepTogether(items)


def build_pdf():
    doc = SimpleDocTemplate(
        OUT_PDF,
        pagesize=A4,
        leftMargin=2.2 * cm,
        rightMargin=2.2 * cm,
        topMargin=2.0 * cm,
        bottomMargin=2.0 * cm,
        title="Bukti Presensi Praktikum SIG - P10 (WebGIS)",
        author="Riya Ratnasari",
    )

    styles = {
        "Title": ParagraphStyle(
            "Title",
            fontName="Times-Bold",
            fontSize=14,
            leading=18,
            textColor=colors.black,
            alignment=TA_LEFT,
        ),
        "Meta": ParagraphStyle(
            "Meta",
            fontName="Times-Roman",
            fontSize=11,
            leading=16,
            textColor=colors.black,
            alignment=TA_LEFT,
        ),
        "SubHead": ParagraphStyle(
            "SubHead",
            fontName="Times-Bold",
            fontSize=11.5,
            leading=15,
            textColor=colors.black,
            alignment=TA_LEFT,
        ),
        "Body": ParagraphStyle(
            "Body",
            fontName="Times-Roman",
            fontSize=10.8,
            leading=15,
            textColor=colors.black,
            alignment=TA_LEFT,
        ),
    }

    usable_w = A4[0] - 4.4 * cm
    story = []

    story.append(Paragraph("Bukti Presensi Praktikum SIG - P10 (WebGIS)", styles["Title"]))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("Nama : Riya Ratnasari", styles["Meta"]))
    story.append(Paragraph("NPM : 065124028", styles["Meta"]))
    story.append(Paragraph("Kelas : GAB A", styles["Meta"]))
    story.append(
        Paragraph(
            'Link WebGIS : <link href="https://kenscenezz.github.io/webgis-bogor-monitoring/">https://kenscenezz.github.io/webgis-bogor-monitoring/</link>',
            styles["Meta"],
        )
    )
    story.append(
        Paragraph(
            'Link GitHub : <link href="https://github.com/Kenscenezz/webgis-bogor-monitoring">https://github.com/Kenscenezz/webgis-bogor-monitoring</link>',
            styles["Meta"],
        )
    )
    story.append(Spacer(1, 6 * mm))

    # 1. QGIS
    story.append(
        section_block(
            "1. Hasil Analisis di QGIS",
            [os.path.join(ROOT, "preview_qgis_map.png")],
            (
                "Di QGIS layer diubah dulu ke UTM 48S supaya bisa di-buffer dalam meter, lalu dibuat buffer "
                "positif (pemukiman 500 m, pendidikan 300 m, kesehatan 300 m) dan negatif (sungai 250 m, "
                "danau 250 m, rel KA 200 m). Setelah Difference dan Centroids, dipilih 3 titik yang dekat jalan "
                "dan posisinya tersebar di Kota Bogor (Mulyaharja, Ciluar, dan Situgede), lalu dibuat radius 2.000 m, "
                "dipasang foto tiap titik, dan diekspor pakai qgis2web."
            ),
            max_w=usable_w,
            max_h=8.2 * cm,
            styles=styles,
        )
    )

    # 2. Home (Hero + Cards)
    story.append(
        section_block(
            "2. Halaman Home",
            [
                os.path.join(SHOTS_DIR, "step_261_shot_1_index_cards.png"),
                os.path.join(SHOTS_DIR, "step_261.png"),
            ],
            (
                "Halaman Home berisi tampilan awal WebGIS yang sudah di-upload ke GitHub Pages. Di bagian bawah "
                "ada info sensor yang dipakai (DHT22, GPS NEO 6M, ESP32) dan 3 kartu titik pemantauan lengkap dengan "
                "foto, koordinat dari ThingSpeak, nama daerahnya, dan tombol langsung ke Google Maps."
            ),
            max_w=usable_w,
            max_h=7.4 * cm,
            styles=styles,
        )
    )

    # 3. Maps
    story.append(
        section_block(
            "3. Halaman Maps",
            [os.path.join(SHOTS_DIR, "step_263_shot_1_gh_maps_overview.png")],
            (
                "Di halaman Maps tampil peta satelit Kota Bogor, batas kelurahan, dan 3 lingkaran radius 2 km untuk "
                "masing-masing titik. Warna lingkaran dan angka suhunya otomatis mengikuti data terbaru dari ThingSpeak "
                "(Titik 1 Mulyaharja 23.50°C, Titik 2 Ciluar 27.50°C, Titik 3 Situgede 33.20°C). Kalau lingkarannya "
                "diklik muncul popup info titik dan fotonya."
            ),
            max_w=usable_w,
            max_h=8.2 * cm,
            styles=styles,
        )
    )

    # 4. Statistik & Grafik ThingSpeak
    story.append(
        section_block(
            "4. Panel Statistik & Grafik ThingSpeak",
            [os.path.join(SHOTS_DIR, "step_269_shot_1_gh_stats_titik1.png")],
            (
                "Saat tombol Lihat Statistik dibuka, muncul jam, koordinat GPS, alamat lokasi, angka suhu dan kelembaban, "
                "serta grafik dari ThingSpeak untuk masing-masing titik (Channel 3622426, 3622428, dan 3622429) yang "
                "datanya dikirim dari 3 project simulasi ESP32 di Wokwi."
            ),
            max_w=usable_w,
            max_h=8.2 * cm,
            styles=styles,
        )
    )

    # 5. About & Catatan Akhir
    story.append(
        section_block(
            "5. Halaman About & Catatan Akhir",
            [os.path.join(SHOTS_DIR, "step_273_shot_1_gh_about.png")],
            (
                "Halaman About berisi profil pembuat WebGIS. Semua tahap dari olah data di QGIS, simulasi Wokwi ke "
                "ThingSpeak, sampai publikasi ke GitHub Pages sudah jalan dan bisa langsung dibuka di link WebGIS di atas."
            ),
            max_w=usable_w,
            max_h=8.2 * cm,
            styles=styles,
        )
    )

    doc.build(story)
    print(f"Created PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF)} bytes)")


if __name__ == "__main__":
    build_pdf()
