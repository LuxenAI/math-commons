"use strict";

// The caller resamples black module centers from the emitted PNG.
// Avoid the detector here so reader agreement measures character decoding.
const fs = require("node:fs");
const Decoder = require("@zxing/library/cjs/core/qrcode/decoder/Decoder").default;

if (process.versions.node !== "24.22.3" ||
    require("@zxing/library/package.json").version !== "0.23.0") {
  throw new Error("Replay requires Node 24.22.3 and @zxing/library 0.23.0");
}
const modules = JSON.parse(fs.readFileSync(0, "utf8"));
const result = new Decoder().decodeBooleanArray(modules);
process.stdout.write(JSON.stringify([result.getText(), result.getECLevel()]));
