import os
import sys
import random
from qgis.core import (
    QgsApplication,
    QgsProject,
    QgsVectorLayer,
    QgsRasterLayer,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsVectorFileWriter,
    QgsField,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsFields,
    QgsSymbol,
    QgsMarkerSymbol,
    QgsFillSymbol,
    QgsRendererCategory,
    QgsCategorizedSymbolRenderer,
    QgsRendererRange,
    QgsGraduatedSymbolRenderer,
    QgsPalLayerSettings,
    QgsTextFormat,
    QgsTextBufferSettings,
    QgsVectorLayerSimpleLabeling,
    QgsEditorWidgetSetup,
    QgsMapSettings,
    QgsMapRendererSequentialJob,
    QgsRectangle,
    QgsWkbTypes,
)
from qgis.PyQt.QtCore import QVariant, QSize, Qt
from qgis.PyQt.QtGui import QColor, QFont

ROOT = r"C:\Users\Asus ROG\Documents\Semester 5\KOTA_BOGOR_WEBGIS"
DATA_DIR = os.path.join(ROOT, "data")
ANALYSIS_DIR = os.path.join(DATA_DIR, "analysis")
UTM_DIR = os.path.join(DATA_DIR, "utm")
SOURCE_DIR = os.path.join(DATA_DIR, "source")
POINTS_DIR = os.path.join(DATA_DIR, "points")
os.makedirs(POINTS_DIR, exist_ok=True)

SELECTED_POINTS = [
    {
        "fid": 3428,
        "id_titik": 1,
        "nama": "Titik 1 - Mulyaharja",
        "kelurahan": "Mulyaharja",
        "kecamatan": "Bogor Selatan",
        "jarak_jln": 0.26,
        "suhu": 24.50,
        "kelembaban": 82,
        "foto": "foto/titik1_mulyaharja.png",
        "shp_name": "titik1.shp",
    },
    {
        "fid": 3822,
        "id_titik": 2,
        "nama": "Titik 2 - Ciluar",
        "kelurahan": "Ciluar",
        "kecamatan": "Bogor Utara",
        "jarak_jln": 2.24,
        "suhu": 28.00,
        "kelembaban": 74,
        "foto": "foto/titik2_ciluar.png",
        "shp_name": "titik2.shp",
    },
    {
        "fid": 2443,
        "id_titik": 3,
        "nama": "Titik 3 - Situgede",
        "kelurahan": "Situgede",
        "kecamatan": "Bogor Barat",
        "jarak_jln": 12.89,
        "suhu": 32.40,
        "kelembaban": 65,
        "foto": "foto/titik3_situgede.png",
        "shp_name": "titik3.shp",
    },
]


def save_vector(layer, out_path, target_crs=None):
    opts = QgsVectorFileWriter.SaveVectorOptions()
    opts.driverName = "ESRI Shapefile"
    opts.fileEncoding = "UTF-8"
    if target_crs is not None:
        opts.ct = QgsCoordinateTransform(
            layer.crs(), target_crs, QgsProject.instance()
        )
    res, err, new_filename, new_layer = QgsVectorFileWriter.writeAsVectorFormatV3(
        layer, out_path, QgsProject.instance().transformContext(), opts
    )
    if res != QgsVectorFileWriter.NoError:
        raise RuntimeError(f"Failed writing {out_path}: {err}")
    return out_path


def main():
    QgsApplication.setPrefixPath(r"C:\Program Files\QGIS 3.44.16\apps\qgis-ltr", True)
    qgs = QgsApplication([], False)
    qgs.initQgis()

    plugins_path = r"C:\Program Files\QGIS 3.44.16\apps\qgis-ltr\python\plugins"
    if plugins_path not in sys.path:
        sys.path.append(plugins_path)

    import processing
    from processing.core.Processing import Processing

    Processing.initialize()

    crs_4326 = QgsCoordinateReferenceSystem("EPSG:4326")
    crs_32748 = QgsCoordinateReferenceSystem("EPSG:32748")
    crs_3857 = QgsCoordinateReferenceSystem("EPSG:3857")

    # 1. Load candidate points from video_union distance layer
    cand_path = os.path.join(ANALYSIS_DIR, "titik_potensial_video_union_distance.gpkg")
    cand_layer = QgsVectorLayer(cand_path, "cand", "ogr")
    if not cand_layer.isValid():
        raise RuntimeError(f"Invalid layer: {cand_path}")

    ct_to_4326 = QgsCoordinateTransform(cand_layer.crs(), crs_4326, QgsProject.instance())

    # Step 9: Export titik1, titik2, titik3 in EPSG:4326
    exported_point_paths = []
    coords_4326 = {}
    for pt_info in SELECTED_POINTS:
        fid = pt_info["fid"]
        feat = cand_layer.getFeature(fid)
        if not feat.isValid():
            raise RuntimeError(f"FID {fid} not found in {cand_path}")

        mem = QgsVectorLayer("Point?crs=EPSG:4326", f"titik{pt_info['id_titik']}", "memory")
        pr = mem.dataProvider()
        pr.addAttributes(cand_layer.fields().toList())
        mem.updateFields()

        new_feat = QgsFeature(mem.fields())
        geom = QgsGeometry(feat.geometry())
        geom.transform(ct_to_4326)
        new_feat.setGeometry(geom)
        new_feat.setAttributes(feat.attributes())
        pr.addFeatures([new_feat])
        mem.updateExtents()

        out_shp = os.path.join(POINTS_DIR, pt_info["shp_name"])
        save_vector(mem, out_shp)
        exported_point_paths.append(out_shp)

        pt_xy = geom.asPoint()
        coords_4326[pt_info["id_titik"]] = (round(pt_xy.x(), 6), round(pt_xy.y(), 6))
        print(f"Exported {out_shp}: lon={pt_xy.x():.6f}, lat={pt_xy.y():.6f}")

    # Step 10: Merge titik1, titik2, titik3 -> titik_pemantauan.shp (EPSG:4326)
    merged_path = os.path.join(POINTS_DIR, "titik_pemantauan.shp")
    processing.run(
        "native:mergevectorlayers",
        {
            "LAYERS": exported_point_paths,
            "CRS": crs_4326,
            "OUTPUT": merged_path,
        },
    )
    print(f"Merged -> {merged_path}")

    # Step 11: Build clean-schema titik_pemantauan_koordinat.shp (EPSG:4326)
    koord_path = os.path.join(POINTS_DIR, "titik_pemantauan_koordinat.shp")
    koord_mem = QgsVectorLayer("Point?crs=EPSG:4326", "titik_pemantauan_koordinat", "memory")
    kpr = koord_mem.dataProvider()
    kpr.addAttributes(
        [
            QgsField("id_titik", QVariant.Int),
            QgsField("nama", QVariant.String, len=100),
            QgsField("kelurahan", QVariant.String, len=80),
            QgsField("kecamatan", QVariant.String, len=80),
            QgsField("jarak_jln", QVariant.Double, len=10, prec=2),
            QgsField("suhu", QVariant.Double, len=10, prec=2),
            QgsField("kelembaban", QVariant.Int),
            QgsField("xcoord", QVariant.Double, len=12, prec=6),
            QgsField("ycoord", QVariant.Double, len=12, prec=6),
            QgsField("foto", QVariant.String, len=255),
        ]
    )
    koord_mem.updateFields()

    feats = []
    for pt_info in SELECTED_POINTS:
        x, y = coords_4326[pt_info["id_titik"]]
        f = QgsFeature(koord_mem.fields())
        f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
        f.setAttributes(
            [
                pt_info["id_titik"],
                pt_info["nama"],
                pt_info["kelurahan"],
                pt_info["kecamatan"],
                pt_info["jarak_jln"],
                pt_info["suhu"],
                pt_info["kelembaban"],
                x,
                y,
                pt_info["foto"],
            ]
        )
        feats.append(f)
    kpr.addFeatures(feats)
    koord_mem.updateExtents()
    save_vector(koord_mem, koord_path)
    print(f"Created clean coordinate layer -> {koord_path}")

    # Step 12a: Reproject to EPSG:32748 -> titik_pemantauan_utm.shp
    utm_pt_path = os.path.join(POINTS_DIR, "titik_pemantauan_utm.shp")
    processing.run(
        "native:reprojectlayer",
        {
            "INPUT": koord_path,
            "TARGET_CRS": crs_32748,
            "OUTPUT": utm_pt_path,
        },
    )
    print(f"Reprojected -> {utm_pt_path}")

    # Step 12b: Buffer 2000 m -> radius_pemantauan.shp
    radius_path = os.path.join(POINTS_DIR, "radius_pemantauan.shp")
    processing.run(
        "native:buffer",
        {
            "INPUT": utm_pt_path,
            "DISTANCE": 2000.0,
            "SEGMENTS": 36,
            "END_CAP_STYLE": 0,
            "JOIN_STYLE": 0,
            "MITER_LIMIT": 2,
            "DISSOLVE": False,
            "OUTPUT": radius_path,
        },
    )
    print(f"Buffered 2000m -> {radius_path}")

    # Step 12c: Export clean Kota Bogor administrative subset (WADMKK = 'Kota Bogor')
    admin_src_path = os.path.join(SOURCE_DIR, "ADMINISTRASIDESA_AR_25K.shp")
    admin_src = QgsVectorLayer(admin_src_path, "admin_src", "ogr")
    admin_src.setSubsetString("\"WADMKK\" = 'Kota Bogor'")
    admin_bogor_path = os.path.join(POINTS_DIR, "administrasi_kota_bogor.shp")
    save_vector(admin_src, admin_bogor_path, target_crs=crs_4326)
    print(f"Exported Kota Bogor admin (68 kelurahan) -> {admin_bogor_path}")

    # Step 13 & 14: Assemble prak_webgis.qgz
    proj = QgsProject.instance()
    proj.clear()
    proj.setTitle("WebGIS Monitoring Suhu dan Kelembaban Kota Bogor")
    proj.setCrs(crs_3857)
    proj.writeEntry("Paths", "/Absolute", False)

    # Basemap: OpenStreetMap XYZ
    osm_uri = "type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png&zmax=19&zmin=0"
    osm_layer = QgsRasterLayer(osm_uri, "OpenStreetMap", "wms")
    proj.addMapLayer(osm_layer, False)

    # Admin layer (Categorized by NAMOBJ, 50% opacity)
    admin_lyr = QgsVectorLayer(admin_bogor_path, "administrasi_kota_bogor", "ogr")
    random.seed(42)
    cats = []
    idx_nam = admin_lyr.fields().indexOf("NAMOBJ")
    unique_vals = sorted(list(admin_lyr.uniqueValues(idx_nam)))
    for val in unique_vals:
        r = random.randint(120, 230)
        g = random.randint(140, 235)
        b = random.randint(130, 235)
        sym = QgsFillSymbol.createSimple(
            {
                "color": f"{r},{g},{b},255",
                "outline_color": "80,95,110,255",
                "outline_width": "0.35",
            }
        )
        cats.append(QgsRendererCategory(val, sym, str(val)))
    admin_lyr.setRenderer(QgsCategorizedSymbolRenderer("NAMOBJ", cats))
    admin_lyr.setOpacity(0.50)
    proj.addMapLayer(admin_lyr, False)

    # Radius layer (Graduated by suhu, labels, attachment widget on foto)
    rad_lyr = QgsVectorLayer(radius_path, "radius_pemantauan", "ogr")
    ranges = [
        QgsRendererRange(
            0.0,
            26.0,
            QgsFillSymbol.createSimple(
                {"color": "43,131,186,255", "outline_color": "24,78,119,255", "outline_width": "0.8"}
            ),
            "Sejuk (< 26.0 °C)",
        ),
        QgsRendererRange(
            26.0,
            30.0,
            QgsFillSymbol.createSimple(
                {"color": "253,174,97,255", "outline_color": "190,105,25,255", "outline_width": "0.8"}
            ),
            "Normal (26.0 - 30.0 °C)",
        ),
        QgsRendererRange(
            30.0,
            50.0,
            QgsFillSymbol.createSimple(
                {"color": "215,25,28,255", "outline_color": "135,15,18,255", "outline_width": "0.8"}
            ),
            "Hangat (> 30.0 °C)",
        ),
    ]
    rad_lyr.setRenderer(QgsGraduatedSymbolRenderer("suhu", ranges))
    rad_lyr.setOpacity(0.55)

    # Labels for radius_pemantauan
    pal = QgsPalLayerSettings()
    pal.fieldName = "format_number(\"suhu\", 1) || ' °C'"
    pal.isExpression = True
    txt_fmt = QgsTextFormat()
    txt_fmt.setFont(QFont("Arial", 10, QFont.Bold))
    txt_fmt.setSize(10)
    txt_fmt.setColor(QColor("#111111"))
    buf = QgsTextBufferSettings()
    buf.setEnabled(True)
    buf.setSize(1.2)
    buf.setColor(QColor("#ffffff"))
    txt_fmt.setBuffer(buf)
    pal.setFormat(txt_fmt)
    rad_lyr.setLabeling(QgsVectorLayerSimpleLabeling(pal))
    rad_lyr.setLabelsEnabled(True)

    # Attachment widget on foto field
    foto_idx = rad_lyr.fields().indexOf("foto")
    if foto_idx >= 0:
        widget_setup = QgsEditorWidgetSetup(
            "ExternalResource",
            {
                "RelativeStorage": 1,
                "DocumentViewer": 1,
                "DefaultRoot": "foto",
                "StorageMode": 0,
                "FileWidget": True,
                "FileWidgetButton": True,
            },
        )
        rad_lyr.setEditorWidgetSetup(foto_idx, widget_setup)
    proj.addMapLayer(rad_lyr, False)

    # Monitoring points layer
    pts_lyr = QgsVectorLayer(koord_path, "titik_pemantauan_koordinat", "ogr")
    pt_sym = QgsMarkerSymbol.createSimple(
        {
            "name": "circle",
            "color": "255,255,255,255",
            "outline_color": "15,23,42,255",
            "outline_width": "0.9",
            "size": "3.6",
        }
    )
    pts_lyr.renderer().setSymbol(pt_sym)
    foto_idx_pt = pts_lyr.fields().indexOf("foto")
    if foto_idx_pt >= 0:
        pts_lyr.setEditorWidgetSetup(
            foto_idx_pt,
            QgsEditorWidgetSetup(
                "ExternalResource",
                {"RelativeStorage": 1, "DocumentViewer": 1, "DefaultRoot": "foto"},
            ),
        )
    proj.addMapLayer(pts_lyr, False)

    # Build Layer Tree order (top to bottom)
    root_tree = proj.layerTreeRoot()
    root_tree.addLayer(pts_lyr)
    root_tree.addLayer(rad_lyr)
    root_tree.addLayer(admin_lyr)
    root_tree.addLayer(osm_layer)

    # Audit group (collapsed & unchecked)
    audit_group = root_tree.addGroup("01_Analisis_Sebelumnya")
    audit_group.setItemVisibilityChecked(False)
    audit_group.setExpanded(False)
    audit_sources = [
        ("area_potensial_video_union", os.path.join(ANALYSIS_DIR, "area_potensial_video_union.gpkg")),
        ("titik_potensial_video_union_distance", os.path.join(ANALYSIS_DIR, "titik_potensial_video_union_distance.gpkg")),
        ("kriteria_positif_video_union", os.path.join(ANALYSIS_DIR, "kriteria_positif_video_union.gpkg")),
        ("kriteria_negatif_union", os.path.join(ANALYSIS_DIR, "kriteria_negatif_union.gpkg")),
        ("jalan_utm", os.path.join(UTM_DIR, "jalan_utm.gpkg")),
    ]
    for lname, lpath in audit_sources:
        al = QgsVectorLayer(lpath, lname, "ogr")
        if al.isValid():
            proj.addMapLayer(al, False)
            node = audit_group.addLayer(al)
            node.setItemVisibilityChecked(False)

    qgz_path = os.path.join(ROOT, "prak_webgis.qgz")
    if not proj.write(qgz_path):
        raise RuntimeError(f"Failed to save QGIS project to {qgz_path}")
    print(f"Saved QGIS project -> {qgz_path}")

    # Render verification preview image (offline vector render so no network stall)
    ms = QgsMapSettings()
    ms.setLayers([pts_lyr, rad_lyr, admin_lyr])
    ms.setDestinationCrs(crs_3857)
    ct_admin = QgsCoordinateTransform(admin_lyr.crs(), crs_3857, proj)
    extent = ct_admin.transformBoundingBox(admin_lyr.extent())
    extent.scale(1.08)
    ms.setExtent(extent)
    ms.setOutputSize(QSize(1280, 800))
    ms.setBackgroundColor(QColor("#f8fafc"))

    job = QgsMapRendererSequentialJob(ms)
    job.start()
    job.waitForFinished()
    img = job.renderedImage()
    preview_path = os.path.join(ROOT, "preview_qgis_map.png")
    img.save(preview_path, "PNG")
    print(f"Saved preview image -> {preview_path}")

    qgs.exitQgis()


if __name__ == "__main__":
    main()
