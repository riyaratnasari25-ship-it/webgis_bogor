const sidebar = document.getElementById("sidebar");
const toggleBtn = document.getElementById("toggle-btn");
if (sidebar) {
  sidebar.classList.toggle("collapsed");
  const mainEl = document.querySelector("main");
  if (mainEl) mainEl.classList.toggle("collapsed");
}

if (toggleBtn && sidebar) {
  toggleBtn.addEventListener("click", () => {
    sidebar.classList.toggle("collapsed");
    const mainEl = document.querySelector("main");
    if (mainEl) mainEl.classList.toggle("collapsed");
    setTimeout(() => {
      if (window.map && typeof window.map.invalidateSize === "function") {
        window.map.invalidateSize();
      }
    }, 350);
  });
}

// Toggle Statistik (only on maps.html)
const toggleStatsBtn = document.getElementById("toggle-statistics");
if (toggleStatsBtn) {
  toggleStatsBtn.addEventListener("click", () => {
    const statisticsSection = document.getElementById("statistics-section");
    const mapsSection = document.querySelector(".webgis-content");
    if (!statisticsSection || !mapsSection) return;

    statisticsSection.classList.toggle("collapsed");
    if (statisticsSection.classList.contains("collapsed")) {
      mapsSection.style.flex = "1";
    } else {
      mapsSection.style.flex = "0.28";
    }
    setTimeout(() => {
      if (window.map && typeof window.map.invalidateSize === "function") {
        window.map.invalidateSize();
      }
    }, 350);
  });
}

// Live Indonesian Clock
function updateClock() {
  const clockEl = document.getElementById("live-clock");
  if (!clockEl) return;
  const now = new Date();
  const datePart = new Intl.DateTimeFormat("id-ID", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "Asia/Jakarta"
  }).format(now);
  const timePart = new Intl.DateTimeFormat("id-ID", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
    timeZone: "Asia/Jakarta"
  }).format(now).replace(/\./g, ":");
  clockEl.innerText = `${datePart}, ${timePart} WIB`;
}

if (document.getElementById("live-clock")) {
  updateClock();
  setInterval(updateClock, 1000);
}

// Global live values shared with maps.html Leaflet GeoJSON updater
window.suhu_dht22_titik1 = "23.50";
window.suhu_dht22_titik2 = "27.50";
window.suhu_dht22_titik3 = "33.20";
window.kelembaban_dht22_titik1 = "82.00";
window.kelembaban_dht22_titik2 = "74.00";
window.kelembaban_dht22_titik3 = "64.00";

function updateRadiusGeoJSON() {
  if (typeof json_radius_pemantauan_2 === "undefined" || !json_radius_pemantauan_2.features) {
    return;
  }
  var temps = [window.suhu_dht22_titik1, window.suhu_dht22_titik2, window.suhu_dht22_titik3];
  var hums = [window.kelembaban_dht22_titik1, window.kelembaban_dht22_titik2, window.kelembaban_dht22_titik3];
  for (var i = 0; i < json_radius_pemantauan_2.features.length && i < 3; i++) {
    json_radius_pemantauan_2.features[i].properties.suhu = parseFloat(temps[i]);
    json_radius_pemantauan_2.features[i].properties.kelembaban = parseFloat(hums[i]);
  }
}
window.updateRadiusGeoJSON = updateRadiusGeoJSON;

async function fetchStatsAndMapData() {
  if (!window.WEBGIS_POINTS || typeof window.fetchPointData !== "function") return;
  for (var i = 0; i < window.WEBGIS_POINTS.length; i++) {
    var pt = window.WEBGIS_POINTS[i];
    var live = await window.fetchPointData(pt);

    window["suhu_dht22_titik" + pt.id] = live.suhu;
    window["kelembaban_dht22_titik" + pt.id] = live.kelembaban;

    var suhuEl = document.getElementById("suhu-titik" + pt.id);
    var humEl = document.getElementById("kelembaban-titik" + pt.id);
    var coordEl = document.getElementById("coordinate" + pt.id);
    var typeEl = document.getElementById("type" + pt.id);
    var addrEl = document.getElementById("address" + pt.id);

    if (suhuEl) suhuEl.innerText = live.suhu + "°C";
    if (humEl) humEl.innerText = live.kelembaban + "%";
    if (coordEl) coordEl.innerText = live.lat + " | " + live.lon;

    if ((typeEl || addrEl) && typeof window.reverseGeocode === "function") {
      var loc = await window.reverseGeocode(
        live.lat,
        live.lon,
        "Kel. " + pt.kelurahan + ", Kec. " + pt.kecamatan + ", Kota Bogor"
      );
      if (typeEl) typeEl.innerText = loc.type;
      if (addrEl) addrEl.innerText = loc.displayName;
    }
  }
  updateRadiusGeoJSON();
  if (typeof window.updateLayer === "function") {
    window.updateLayer();
  }
}

if (document.getElementById("suhu-titik1")) {
  fetchStatsAndMapData();
  setInterval(fetchStatsAndMapData, 10000);
}
