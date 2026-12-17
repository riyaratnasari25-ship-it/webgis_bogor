import json
import os
import random
import shutil
from osgeo import ogr, osr

ogr.UseExceptions()

ROOT = r"C:\Users\Asus ROG\Documents\Semester 5\KOTA_BOGOR_WEBGIS"
POINTS_DIR = os.path.join(ROOT, "data", "points")
FOTO_DIR = os.path.join(ROOT, "foto")
EXPORT_DIR = os.path.join(ROOT, "qgis2web_export")

PLUGIN_LEAFLET = os.path.join(
    os.environ["APPDATA"],
    r"QGIS\QGIS3\profiles\default\python\plugins\qgis2web\leaflet",
)
PLUGIN_WEBFONTS = os.path.join(
    os.environ["APPDATA"],
    r"QGIS\QGIS3\profiles\default\python\plugins\qgis2web\webfonts",
)


def shp_to_geojson_dict(shp_path, target_epsg=4326, fields_keep=None):
    ds = ogr.Open(shp_path)
    lyr = ds.GetLayer(0)
    src_srs = lyr.GetSpatialRef()
    dst_srs = osr.SpatialReference()
    dst_srs.ImportFromEPSG(target_epsg)
    dst_srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)

    ct = None
    if src_srs is not None:
        src_srs_clone = src_srs.Clone()
        src_srs_clone.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        if not src_srs_clone.IsSame(dst_srs):
            ct = osr.CoordinateTransformation(src_srs_clone, dst_srs)

    features = []
    for feat in lyr:
        geom = feat.GetGeometryRef().Clone()
        if ct is not None:
            geom.Transform(ct)
        geom_2d = geom
        geom_2d.FlattenTo2D()
        props = {}
        defn = lyr.GetLayerDefn()
        for i in range(defn.GetFieldCount()):
            fname = defn.GetFieldDefn(i).GetNameRef()
            if fields_keep is None or fname in fields_keep:
                props[fname] = feat.GetField(fname)
        features.append(
            {
                "type": "Feature",
                "properties": props,
                "geometry": json.loads(geom_2d.ExportToJson()),
            }
        )
    return {
        "type": "FeatureCollection",
        "name": os.path.splitext(os.path.basename(shp_path))[0],
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"},
        },
        "features": features,
    }


def write_geojson_js(data_dict, var_name, out_path):
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"var {var_name} = ")
        json.dump(data_dict, f, ensure_ascii=False)
        f.write(";\n")


def copy_vendor_assets():
    for sub in ["css", "js", "data", "images", "legend", "webfonts"]:
        os.makedirs(os.path.join(EXPORT_DIR, sub), exist_ok=True)

    css_files = [
        "leaflet.css",
        "L.Control.Layers.Tree.css",
        "L.Control.Locate.min.css",
        "fontawesome-all.min.css",
        "leaflet-search.css",
        "leaflet.photon.css",
        "leaflet-measure.css",
    ]
    for fn in css_files:
        src = os.path.join(PLUGIN_LEAFLET, "css", fn)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(EXPORT_DIR, "css", fn))

    css_images_src = os.path.join(PLUGIN_LEAFLET, "css", "images")
    if os.path.isdir(css_images_src):
        shutil.copytree(
            css_images_src,
            os.path.join(EXPORT_DIR, "css", "images"),
            dirs_exist_ok=True,
        )

    js_files = [
        "leaflet.js",
        "L.Control.Layers.Tree.min.js",
        "L.Control.Locate.min.js",
        "leaflet.rotatedMarker.js",
        "leaflet.pattern.js",
        "leaflet-hash.js",
        "Autolinker.min.js",
        "rbush.min.js",
        "labelgun.min.js",
        "labels.js",
        "leaflet-measure.js",
        "leaflet-search.js",
        "leaflet.photon.js",
        "qgis2web_expressions.js",
    ]
    for fn in js_files:
        src = os.path.join(PLUGIN_LEAFLET, "js", fn)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(EXPORT_DIR, "js", fn))

    js_images_src = os.path.join(PLUGIN_LEAFLET, "js", "images")
    if os.path.isdir(js_images_src):
        shutil.copytree(
            js_images_src,
            os.path.join(EXPORT_DIR, "js", "images"),
            dirs_exist_ok=True,
        )

    leaflet_images_src = os.path.join(PLUGIN_LEAFLET, "images")
    if os.path.isdir(leaflet_images_src):
        shutil.copytree(
            leaflet_images_src,
            os.path.join(EXPORT_DIR, "images"),
            dirs_exist_ok=True,
        )

    if os.path.isdir(PLUGIN_WEBFONTS):
        shutil.copytree(
            PLUGIN_WEBFONTS,
            os.path.join(EXPORT_DIR, "webfonts"),
            dirs_exist_ok=True,
        )

    # Copy station photos
    for fn in os.listdir(FOTO_DIR):
        if fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            shutil.copy2(os.path.join(FOTO_DIR, fn), os.path.join(EXPORT_DIR, "images", fn))


def build_qgis2web_css():
    css = """html, body {
    width: 100%;
    height: 100%;
    padding: 0;
    margin: 0;
}
#map {
    width: 100%;
    height: 100%;
    padding: 0;
    margin: 0;
}
.leaflet-container {
    background: #ffffff;
    font-family: Arial, Helvetica, sans-serif;
}
.info {
    padding: 8px 12px;
    font: 14px/18px Arial, Helvetica, sans-serif;
    background: rgba(255, 255, 255, 0.92);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
    border-radius: 6px;
    color: #1e293b;
}
.info h2 {
    margin: 0 0 2px 0;
    font-size: 16px;
    color: #0f172a;
}
.info p {
    margin: 0;
    font-size: 12px;
    color: #475569;
}
.leaflet-popup-content table {
    border-collapse: collapse;
    width: 100%;
    font-size: 12.5px;
}
.leaflet-popup-content th {
    text-align: left;
    padding: 4px 8px 4px 0;
    color: #334155;
    vertical-align: top;
    white-space: nowrap;
}
.leaflet-popup-content td {
    padding: 4px 0;
    color: #0f172a;
}
.leaflet-popup-content img.popup-station-img {
    width: 100%;
    max-width: 240px;
    height: 135px;
    object-fit: cover;
    border-radius: 6px;
    margin-top: 6px;
    border: 1px solid #cbd5e1;
}
.custom-label div {
    background: rgba(15, 23, 42, 0.78);
    color: #ffffff;
    font-weight: 700;
    font-size: 12px;
    padding: 2px 7px;
    border-radius: 999px;
    border: 1.5px solid #ffffff;
    white-space: nowrap;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.4);
    text-align: center;
}
.legend-swatch {
    display: inline-block;
    width: 13px;
    height: 13px;
    margin-right: 5px;
    vertical-align: middle;
    border: 1px solid #334155;
    border-radius: 2px;
}
.leaflet-control-layers-expanded {
    max-height: 360px;
    overflow-y: auto;
    font-size: 12.5px;
}
"""
    with open(os.path.join(EXPORT_DIR, "css", "qgis2web.css"), "w", encoding="utf-8") as f:
        f.write(css)


def build_color_map(admin_gj):
    random.seed(42)
    colors = {}
    for feat in admin_gj["features"]:
        name = feat["properties"].get("NAMOBJ", "Kelurahan")
        if name not in colors:
            r = random.randint(120, 230)
            g = random.randint(140, 235)
            b = random.randint(130, 235)
            colors[name] = f"rgba({r},{g},{b},0.4)"
    return colors


def build_index_html(admin_colors):
    color_map_json = json.dumps(admin_colors, ensure_ascii=False)
    html = f"""<!doctype html>
<html lang="id">
    <head>
        <meta charset="utf-8">
        <meta http-equiv="X-UA-Compatible" content="IE=edge">
        <meta name="viewport" content="initial-scale=1,user-scalable=no,maximum-scale=1,width=device-width">
        <meta name="mobile-web-app-capable" content="yes">
        <meta name="apple-mobile-web-app-capable" content="yes">
        <link rel="stylesheet" href="css/leaflet.css">
        <link rel="stylesheet" href="css/L.Control.Layers.Tree.css">
        <link rel="stylesheet" href="css/L.Control.Locate.min.css">
        <link rel="stylesheet" href="css/qgis2web.css">
        <link rel="stylesheet" href="css/fontawesome-all.min.css">
        <link rel="stylesheet" href="css/leaflet-search.css">
        <link rel="stylesheet" href="css/leaflet.photon.css">
        <link rel="stylesheet" href="css/leaflet-measure.css">
        <title>WebGIS Monitoring Suhu dan Kelembaban Kota Bogor (qgis2web)</title>
    </head>
    <body>
        <div id="map"></div>
        <script src="js/qgis2web_expressions.js"></script>
        <script src="js/leaflet.js"></script>
        <script src="js/L.Control.Layers.Tree.min.js"></script>
        <script src="js/L.Control.Locate.min.js"></script>
        <script src="js/leaflet.rotatedMarker.js"></script>
        <script src="js/leaflet.pattern.js"></script>
        <script src="js/leaflet-hash.js"></script>
        <script src="js/Autolinker.min.js"></script>
        <script src="js/rbush.min.js"></script>
        <script src="js/labelgun.min.js"></script>
        <script src="js/labels.js"></script>
        <script src="js/leaflet.photon.js"></script>
        <script src="js/leaflet-measure.js"></script>
        <script src="js/leaflet-search.js"></script>
        <script src="data/administrasi_kota_bogor_1.js"></script>
        <script src="data/radius_pemantauan_2.js"></script>
        <script src="data/titik_pemantauan_koordinat_3.js"></script>
        <script>
        var highlightLayer;
        function highlightFeature(e) {{
            highlightLayer = e.target;
            if (e.target.feature.geometry.type === 'LineString' || e.target.feature.geometry.type === 'MultiLineString') {{
                highlightLayer.setStyle({{
                    color: 'rgba(255, 255, 0, 0.7)'
                }});
            }} else {{
                highlightLayer.setStyle({{
                    fillColor: 'rgba(255, 255, 0, 0.7)',
                    fillOpacity: 0.7
                }});
            }}
        }}

        var map = L.map('map', {{
            zoomControl: false,
            maxZoom: 22,
            minZoom: 10
        }}).fitBounds([[-6.685, 106.725], [-6.505, 106.855]]);

        var hash = new L.Hash(map);
        map.attributionControl.setPrefix('<a href="https://github.com/tomchadwin/qgis2web" target="_blank">qgis2web</a> &middot; <a href="https://leafletjs.com">Leaflet</a> &middot; QGIS');

        var zoomControl = L.control.zoom({{ position: 'topleft' }}).addTo(map);

        var FullscreenControl = L.Control.extend({{
            options: {{ position: 'topleft' }},
            onAdd: function () {{
                var container = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                var btn = L.DomUtil.create('a', 'fas fa-expand', container);
                btn.href = '#';
                btn.title = 'Layar Penuh';
                btn.style.fontSize = '14px';
                btn.style.lineHeight = '30px';
                L.DomEvent.on(btn, 'click', function (e) {{
                    L.DomEvent.stop(e);
                    var mapEl = document.getElementById('map');
                    if (!document.fullscreenElement) {{
                        (mapEl.requestFullscreen || document.documentElement.requestFullscreen).call(mapEl);
                    }} else {{
                        document.exitFullscreen();
                    }}
                }});
                return container;
            }}
        }});
        map.addControl(new FullscreenControl());

        L.control.locate({{ locateOptions: {{ maxZoom: 19 }} }}).addTo(map);
        var measureControl = new L.Control.Measure({{
            position: 'topleft',
            primaryLengthUnit: 'meters',
            secondaryLengthUnit: 'kilometers',
            primaryAreaUnit: 'sqmeters',
            secondaryAreaUnit: 'hectares'
        }});
        measureControl.addTo(map);
        var measureToggle = document.getElementsByClassName('leaflet-control-measure-toggle')[0];
        if (measureToggle) {{
            measureToggle.innerHTML = '';
            measureToggle.className += ' fas fa-ruler';
        }}

        var title = new L.Control({{ position: 'topleft' }});
        title.onAdd = function () {{
            this._div = L.DomUtil.create('div', 'info');
            this._div.innerHTML = '<h2>WebGIS Suhu &amp; Kelembaban Kota Bogor</h2><p>Radius Pemantauan 2.000 m</p>';
            return this._div;
        }};
        title.addTo(map);

        map.createPane('pane_OSMStandard_0');
        map.getPane('pane_OSMStandard_0').style.zIndex = 400;
        var layer_OSMStandard_0 = L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            pane: 'pane_OSMStandard_0',
            opacity: 1.0,
            attribution: '&copy; OpenStreetMap contributors',
            minZoom: 10,
            maxZoom: 22
        }}).addTo(map);

        map.createPane('pane_EsriSatellite_0');
        map.getPane('pane_EsriSatellite_0').style.zIndex = 401;
        var layer_EsriSatellite_0 = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
            pane: 'pane_EsriSatellite_0',
            opacity: 1.0,
            attribution: '&copy; Esri World Imagery',
            minZoom: 10,
            maxZoom: 22
        }});

        var adminColors = {color_map_json};
        function pop_administrasi_kota_bogor_1(feature, layer) {{
            layer.on({{
                mouseout: function (e) {{
                    for (var i in e.target._eventParents) {{
                        if (typeof e.target._eventParents[i].resetStyle === 'function') {{
                            e.target._eventParents[i].resetStyle(e.target);
                        }}
                    }}
                }},
                mouseover: highlightFeature
            }});
            var p = feature.properties;
            var popupContent = '<table>' +
                '<tr><th>Kelurahan</th><td>' + (p.NAMOBJ || '-') + '</td></tr>' +
                '<tr><th>Kecamatan</th><td>' + (p.WADMKC || '-') + '</td></tr>' +
                '<tr><th>Kota</th><td>' + (p.WADMKK || 'Kota Bogor') + '</td></tr>' +
                '</table>';
            layer.bindPopup(popupContent, {{ maxHeight: 320 }});
        }}
        function style_administrasi_kota_bogor_1_0(feature) {{
            var fill = adminColors[feature.properties.NAMOBJ] || 'rgba(148,163,184,0.4)';
            return {{
                pane: 'pane_administrasi_kota_bogor_1',
                opacity: 1,
                color: 'rgba(71,85,105,0.75)',
                weight: 1.0,
                fill: true,
                fillOpacity: 1,
                fillColor: fill,
                interactive: true
            }};
        }}
        map.createPane('pane_administrasi_kota_bogor_1');
        map.getPane('pane_administrasi_kota_bogor_1').style.zIndex = 402;
        var layer_administrasi_kota_bogor_1 = new L.geoJson(json_administrasi_kota_bogor_1, {{
            attribution: '',
            interactive: true,
            dataVar: 'json_administrasi_kota_bogor_1',
            layerName: 'layer_administrasi_kota_bogor_1',
            pane: 'pane_administrasi_kota_bogor_1',
            onEachFeature: pop_administrasi_kota_bogor_1,
            style: style_administrasi_kota_bogor_1_0
        }}).addTo(map);

        function style_radius_pemantauan_2_0(feature) {{
            var suhu = parseFloat(feature.properties.suhu);
            var fillColor = 'rgba(253,174,97,0.55)';
            var strokeColor = 'rgba(190,105,25,0.95)';
            if (!isNaN(suhu)) {{
                if (suhu < 26.0) {{
                    fillColor = 'rgba(43,131,186,0.55)';
                    strokeColor = 'rgba(24,78,119,0.95)';
                }} else if (suhu > 30.0) {{
                    fillColor = 'rgba(215,25,28,0.55)';
                    strokeColor = 'rgba(135,15,18,0.95)';
                }}
            }}
            return {{
                pane: 'pane_radius_pemantauan_2',
                opacity: 1,
                color: strokeColor,
                weight: 2.0,
                fill: true,
                fillOpacity: 1,
                fillColor: fillColor,
                interactive: true
            }};
        }}

        function resolveFotoPath(raw) {{
            if (!raw) return '';
            var file = String(raw).split('/').pop().split('\\\\').pop();
            return 'images/' + file;
        }}

        function pop_radius_pemantauan_2(feature, layer) {{
            layer.on({{
                mouseout: function (e) {{
                    for (var i in e.target._eventParents) {{
                        if (typeof e.target._eventParents[i].resetStyle === 'function') {{
                            e.target._eventParents[i].resetStyle(e.target);
                        }}
                    }}
                }},
                mouseover: highlightFeature
            }});
            var p = feature.properties;
            var imgSrc = resolveFotoPath(p.foto);
            var popupContent = '<table>' +
                '<tr><th>Titik</th><td><strong>' + (p.nama || '-') + '</strong></td></tr>' +
                '<tr><th>Kelurahan</th><td>' + (p.kelurahan || '-') + '</td></tr>' +
                '<tr><th>Kecamatan</th><td>' + (p.kecamatan || '-') + '</td></tr>' +
                '<tr><th>Jarak ke Jalan</th><td>' + (p.jarak_jln !== undefined ? p.jarak_jln + ' m' : '-') + '</td></tr>' +
                '<tr><th>Suhu</th><td>' + (p.suhu !== undefined ? p.suhu + ' °C' : '-') + '</td></tr>' +
                '<tr><th>Kelembaban</th><td>' + (p.kelembaban !== undefined ? p.kelembaban + ' %' : '-') + '</td></tr>' +
                '<tr><th>Koordinat</th><td>' + p.ycoord + ', ' + p.xcoord + '</td></tr>' +
                '</table>' +
                (imgSrc ? '<img class="popup-station-img" src="' + imgSrc + '" alt="' + (p.nama || 'Foto Stasiun') + '" />' : '');
            layer.bindPopup(popupContent, {{ maxHeight: 420 }});
        }}

        map.createPane('pane_radius_pemantauan_2');
        map.getPane('pane_radius_pemantauan_2').style.zIndex = 403;
        var layer_radius_pemantauan_2 = new L.geoJson(json_radius_pemantauan_2, {{
            attribution: '',
            interactive: true,
            dataVar: 'json_radius_pemantauan_2',
            layerName: 'layer_radius_pemantauan_2',
            pane: 'pane_radius_pemantauan_2',
            onEachFeature: pop_radius_pemantauan_2,
            style: style_radius_pemantauan_2_0
        }}).addTo(map);

        map.createPane('pane_titik_pemantauan_koordinat_3');
        map.getPane('pane_titik_pemantauan_koordinat_3').style.zIndex = 404;
        var layer_titik_pemantauan_koordinat_3 = new L.geoJson(json_titik_pemantauan_koordinat_3, {{
            attribution: '',
            interactive: true,
            dataVar: 'json_titik_pemantauan_koordinat_3',
            layerName: 'layer_titik_pemantauan_koordinat_3',
            pane: 'pane_titik_pemantauan_koordinat_3',
            pointToLayer: function (feature, latlng) {{
                return L.circleMarker(latlng, {{
                    radius: 6,
                    color: '#0f172a',
                    weight: 2,
                    fillColor: '#ffffff',
                    fillOpacity: 1
                }});
            }},
            onEachFeature: function (feature, layer) {{
                var p = feature.properties;
                layer.bindTooltip(p.nama + ' (' + p.suhu + ' °C)', {{ direction: 'top', offset: [0, -6] }});
            }}
        }}).addTo(map);

        // Address geocoder search (Photon)
        if (L.Control && L.Control.Photon) {{
            new L.Control.Photon({{
                url: 'https://photon.komoot.io/api/?',
                placeholder: 'Cari alamat di Bogor...',
                position: 'topright'
            }}).addTo(map);
        }}

        // Layer Tree control
        var overlaysTree = [
            {{ label: '<span class="legend-swatch" style="background:#ffffff;border-radius:50%;"></span> Titik Pemantauan', layer: layer_titik_pemantauan_koordinat_3 }},
            {{ label: 'Radius Pemantauan (2 km)<br>' +
                      '&nbsp;&nbsp;<span class="legend-swatch" style="background:rgba(43,131,186,0.7);"></span> Sejuk (&lt; 26 °C)<br>' +
                      '&nbsp;&nbsp;<span class="legend-swatch" style="background:rgba(253,174,97,0.7);"></span> Normal (26–30 °C)<br>' +
                      '&nbsp;&nbsp;<span class="legend-swatch" style="background:rgba(215,25,28,0.7);"></span> Hangat (&gt; 30 °C)',
               layer: layer_radius_pemantauan_2 }},
            {{ label: '<span class="legend-swatch" style="background:rgba(148,163,184,0.4);"></span> Administrasi Kota Bogor', layer: layer_administrasi_kota_bogor_1 }},
            {{ label: 'Basemap', children: [
                {{ label: 'OpenStreetMap', layer: layer_OSMStandard_0, radioGroup: 'bm' }},
                {{ label: 'Esri Satellite', layer: layer_EsriSatellite_0, radioGroup: 'bm' }}
            ]}}
        ];
        var lay = L.control.layers.tree(null, overlaysTree, {{ collapsed: false }});
        lay.addTo(map);

        // Search by point name
        map.addControl(new L.Control.Search({{
            layer: layer_titik_pemantauan_koordinat_3,
            propertyName: 'nama',
            initial: false,
            hideMarkerOnCollapse: true,
            textPlaceholder: 'Cari titik pemantauan...'
        }}));
        </script>
    </body>
</html>
"""
    with open(os.path.join(EXPORT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def main():
    copy_vendor_assets()
    build_qgis2web_css()

    admin_gj = shp_to_geojson_dict(
        os.path.join(POINTS_DIR, "administrasi_kota_bogor.shp"),
        target_epsg=4326,
        fields_keep={"NAMOBJ", "WADMKC", "WADMKK"},
    )
    rad_gj = shp_to_geojson_dict(
        os.path.join(POINTS_DIR, "radius_pemantauan.shp"),
        target_epsg=4326,
    )
    pts_gj = shp_to_geojson_dict(
        os.path.join(POINTS_DIR, "titik_pemantauan_koordinat.shp"),
        target_epsg=4326,
    )

    write_geojson_js(
        admin_gj,
        "json_administrasi_kota_bogor_1",
        os.path.join(EXPORT_DIR, "data", "administrasi_kota_bogor_1.js"),
    )
    write_geojson_js(
        rad_gj,
        "json_radius_pemantauan_2",
        os.path.join(EXPORT_DIR, "data", "radius_pemantauan_2.js"),
    )
    write_geojson_js(
        pts_gj,
        "json_titik_pemantauan_koordinat_3",
        os.path.join(EXPORT_DIR, "data", "titik_pemantauan_koordinat_3.js"),
    )

    admin_colors = build_color_map(admin_gj)
    build_index_html(admin_colors)

    print("qgis2web_export summary:")
    print("  admin features:", len(admin_gj["features"]))
    print("  radius features:", len(rad_gj["features"]))
    print("  point features:", len(pts_gj["features"]))


if __name__ == "__main__":
    main()
