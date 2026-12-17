// ThingSpeak Read-Only Configuration for Kota Bogor WebGIS
// IMPORTANT: Never store ThingSpeak Write API Keys in frontend JavaScript!

window.WEBGIS_POINTS = [
  {
    id: 1,
    channelId: "3622426",
    readApiKey: "9GN0LR5IZQMNNSFN",
    nama: "Titik 1 - Mulyaharja",
    kelurahan: "Mulyaharja",
    kecamatan: "Bogor Selatan",
    jarak_jln: 0.26,
    lat: -6.654252,
    lon: 106.772471,
    suhu: 23.5,
    kelembaban: 82,
    foto: "images/titik1_mulyaharja.png"
  },
  {
    id: 2,
    channelId: "3622428",
    readApiKey: "KJNK4E64DZ4CE1C3",
    nama: "Titik 2 - Ciluar",
    kelurahan: "Ciluar",
    kecamatan: "Bogor Utara",
    jarak_jln: 2.24,
    lat: -6.560175,
    lon: 106.824212,
    suhu: 27.5,
    kelembaban: 74,
    foto: "images/titik2_ciluar.png"
  },
  {
    id: 3,
    channelId: "3622429",
    readApiKey: "UC8B8NOHD4QJN13C",
    nama: "Titik 3 - Situgede",
    kelurahan: "Situgede",
    kecamatan: "Bogor Barat",
    jarak_jln: 12.89,
    lat: -6.554917,
    lon: 106.745107,
    suhu: 33.2,
    kelembaban: 64,
    foto: "images/titik3_situgede.png"
  }
];

window.fetchPointData = async function (pt) {
  var url =
    "https://api.thingspeak.com/channels/" +
    encodeURIComponent(pt.channelId) +
    "/feeds/last.json?timezone=Asia%2FJakarta&api_key=" +
    encodeURIComponent(pt.readApiKey);
  try {
    var resp = await fetch(url);
    if (!resp.ok) throw new Error("HTTP " + resp.status);
    var data = await resp.json();
    var latVal = parseFloat(data.field1);
    var lonVal = parseFloat(data.field2);
    var humVal = parseFloat(data.field3);
    var tempVal = parseFloat(data.field4);
    return {
      lat: !isNaN(latVal) && latVal !== 0 ? latVal.toFixed(6) : pt.lat.toFixed(6),
      lon: !isNaN(lonVal) && lonVal !== 0 ? lonVal.toFixed(6) : pt.lon.toFixed(6),
      kelembaban: !isNaN(humVal) ? humVal.toFixed(2) : Number(pt.kelembaban).toFixed(2),
      suhu: !isNaN(tempVal) ? tempVal.toFixed(2) : Number(pt.suhu).toFixed(2),
      createdAt: data.created_at || null,
      source: !isNaN(tempVal) ? "thingspeak" : "fallback"
    };
  } catch (err) {
    console.warn("ThingSpeak fetch fallback for Titik " + pt.id + ":", err);
    return {
      lat: pt.lat.toFixed(6),
      lon: pt.lon.toFixed(6),
      kelembaban: Number(pt.kelembaban).toFixed(2),
      suhu: Number(pt.suhu).toFixed(2),
      createdAt: null,
      source: "fallback"
    };
  }
};

(function () {
  var geocodeCache = {};
  var queue = Promise.resolve();
  var lastRequestAt = 0;

  function sleep(ms) {
    return new Promise(function (resolve) {
      setTimeout(resolve, ms);
    });
  }

  window.reverseGeocode = function (lat, lon, fallbackLabel) {
    var key = Number(lat).toFixed(4) + "," + Number(lon).toFixed(4);
    if (geocodeCache[key]) {
      return Promise.resolve(geocodeCache[key]);
    }
    queue = queue.then(async function () {
      if (geocodeCache[key]) return geocodeCache[key];
      var elapsed = Date.now() - lastRequestAt;
      if (elapsed < 1100) {
        await sleep(1100 - elapsed);
      }
      lastRequestAt = Date.now();
      try {
        var url =
          "https://nominatim.openstreetmap.org/reverse?lat=" +
          encodeURIComponent(lat) +
          "&lon=" +
          encodeURIComponent(lon) +
          "&format=json&accept-language=id";
        var resp = await fetch(url);
        if (!resp.ok) throw new Error("Nominatim HTTP " + resp.status);
        var json = await resp.json();
        var addr = json.address || {};
        var shortName =
          addr.road ||
          addr.neighbourhood ||
          addr.quarter ||
          addr.village ||
          addr.suburb ||
          addr.city_district ||
          addr.city ||
          fallbackLabel;
        var result = {
          shortName: shortName,
          type: json.type || "residential",
          displayName: json.display_name || fallbackLabel
        };
        geocodeCache[key] = result;
        return result;
      } catch (err) {
        return {
          shortName: fallbackLabel,
          type: "residential",
          displayName: fallbackLabel
        };
      }
    });
    return queue;
  };
})();
