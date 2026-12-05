// Light bar presence -> this Shelly plug. No Home Assistant, no network: Bluetooth only.
//
// The light bar broadcasts "present" or "away" (BTHome v2: packet id + presence object) when its
// Shelly flag is on. This script listens for it and switches this plug's relay:
//   away -> off;  back -> on again, but only if this script switched it off (a lamp you
//   switched off by hand stays off). If the bar goes quiet (unplugged), nothing happens.
//
// Install: the Shelly's web page (its IP) -> Scripts -> Create script -> paste -> Save -> Start,
// and switch on "Run on startup". Needs a Shelly with Bluetooth scripting: Plus, Pro, Gen3 or
// Gen4 (a Gen1 "Shelly Plug S" has no Bluetooth). On firmware older than 2.0, also switch
// Bluetooth on under Settings -> Bluetooth.
// If the console says Start or Subscribe is undefined, write them in lower case
// (BLE.Scanner.start / subscribe): Shelly's docs and their own examples disagree.

let CONFIG = {
  // The light bar's Bluetooth address, lower case. `python3 lightbar-ble.py info` prints it (mac=...).
  bar_mac: "00:00:00:00:00:00",
  switch_id: 0,
  off_when_away: true,
  on_when_back: true,
  debug: true,          // prints to the script console; set false when it works
};

let lastId = -1;
let offByUs = false;

function log(s) {
  if (CONFIG.debug) print("[lightbar] " + s);
}

function onPresence(present) {
  Shelly.call("Switch.GetStatus", { id: CONFIG.switch_id }, function (st) {
    if (!st) return;
    if (!present) {
      if (CONFIG.off_when_away && st.output) {
        Shelly.call("Switch.Set", { id: CONFIG.switch_id, on: false });
        offByUs = true;
        log("away: switched off");
      }
    } else if (offByUs && !st.output && CONFIG.on_when_back) {
      Shelly.call("Switch.Set", { id: CONFIG.switch_id, on: true });
      offByUs = false;
      log("back: switched on");
    } else {
      offByUs = false;
    }
  });
}

function onScan(ev, res) {
  if (ev !== BLE.Scanner.SCAN_RESULT) return;
  if (res.addr !== CONFIG.bar_mac) return;
  if (typeof res.service_data !== "object") return;
  let d = res.service_data["fcd2"];
  if (typeof d !== "string" || d.length < 5) return;
  if (d.at(0) !== 0x40) return;            // BTHome v2, not encrypted
  let id = -1;
  let present = -1;
  let i = 1;
  while (i + 1 < d.length) {
    let obj = d.at(i);
    if (obj === 0x00) { id = d.at(i + 1); i += 2; }
    else if (obj === 0x25) { present = d.at(i + 1); i += 2; }
    else break;
  }
  if (id < 0 || present < 0 || id === lastId) return;
  lastId = id;
  log("packet " + JSON.stringify(id) + ", present " + JSON.stringify(present));
  onPresence(present === 1);
}

if (BLE.Scanner.isRunning()) {
  log("scanner already running (managed by the device)");
} else if (!BLE.Scanner.Start({ duration_ms: BLE.Scanner.INFINITE_SCAN, active: false })) {
  print("[lightbar] could not start the Bluetooth scanner");
}
BLE.Scanner.Subscribe(onScan);
print("[lightbar] listening for " + CONFIG.bar_mac);
