"use strict";
// Pass no ECI to the installed QR parser, including on split Byte runs.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const parser = require("@zxing/library/cjs/core/qrcode/decoder/DecodedBitStreamParser").default;
const Builder = require("@zxing/library/cjs/core/util/StringBuilder").default;
assert.equal(process.versions.node, "24.22.3");
assert.equal(require("@zxing/library/package.json").version, "0.23.0");

function guess(raw) {
    const data = Buffer.from(raw, "hex");
    let i = 0;
    const source = {
        available: () => 8 * (data.length - i),
        readBits: n => { assert.equal(n, 8); return data[i++]; }
    };
    const result = new Builder();
    parser.decodeByteSegment(source, result, data.length, null, [], null);
    assert.equal(i, data.length);
    return result.toString();
}
process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0, "utf8")).map(guess)));
