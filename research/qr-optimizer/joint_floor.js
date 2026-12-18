"use strict";
// Decode one whole segment with exactly the installed readers' parser.
// Python supplies C++ raw bytes. Recover the QR payload words here.
const fs = require("node:fs");
const assert = require("node:assert/strict");
assert.equal(process.versions.node,"24.22.3");
assert.equal(require("@zxing/library/package.json").version,"0.23.0");
const E = require("@zxing/library/cjs/core/common/CharacterSetECI").default;
const P = require("@zxing/library/cjs/core/qrcode/decoder/DecodedBitStreamParser").default;
const Builder = require("@zxing/library/cjs/core/util/StringBuilder").default;
const eci = n => E.getCharacterSetECIByValue(n);
const assignments = [];
for (let n=0; n<900; n++) {
    try { eci(n); assignments.push(n); } catch {}
}
for (const [a,b] of [[0,2],[1,3],[170,27]]) assert.equal(eci(a).getName(),eci(b).getName());
const unsupported = assignments.filter(n => {
    try { new TextDecoder(eci(n).getName()); return false; }
    catch { return true; }
});
assert.deepEqual(unsupported,[0,2,25,30]);

function pair(m,a,b) {
    if (m===8 && b>=0x40 && b<=0xfc && b!==0x7f) {
        if (a>=0x81 && a<=0x9f) return (a-0x81)*0xc0 + b-0x40;
        if (a>=0xe0 && 256*a+b<=0xebbf) return (a-0xc1)*0xc0 + b-0x40;
    }
    if (m===13 && b>=0xa1 && b<=0xfe) {
        if (a>=0xa1 && a<=0xaa) return (a-0xa1)*0x60 + b-0xa1;
        if (a>=0xb0 && a<=0xfa) return (a-0xa6)*0x60 + b-0xa1;
    }
    return null;
}

function decode([m,e,hex]) {
    const raw = Buffer.from(hex,"hex");
    const words = [];
    if (m===4) words.push(...raw);
    else {
        assert([8,13].includes(m) && raw.length%2===0);
        for (let i=0; i<raw.length; i+=2) {
            const w = pair(m,raw[i],raw[i+1]);
            if (w===null) return null;
            assert(0<=w && w<8192);
            words.push(w);
        }
    }
    const width = m===4 ? 8 : 13;
    let pos = 0;
    const bits = {
        available: () => (words.length-pos)*width,
        readBits: n => { assert.equal(n,width); assert(pos<words.length); return words[pos++]; }
    };
    const result = new Builder();
    if (m===4) {
        try { P.decodeByteSegment(bits,result,words.length,eci(e),[],null); }
        catch (error) {
            if (!unsupported.includes(e)) throw error;
            return null;
        }
        assert(!unsupported.includes(e));
    } else if (m===8) P.decodeKanjiSegment(bits,result,words.length);
    else P.decodeHanziSegment(bits,result,words.length);
    assert.equal(pos,words.length);
    return result.toString();
}

assert.equal(decode([4,26,"efbbbf"]),"");
assert.equal(decode([4,30,"a1c0"]),null);
assert.equal(decode([13,0,"a1c0"]),"±");
assert.equal(decode([8,0,"e1a1"]),"癸");
const queries = JSON.parse(fs.readFileSync(0,"utf8"));
process.stdout.write(JSON.stringify([assignments,queries.map(decode)]));
