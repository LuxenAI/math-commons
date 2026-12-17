"use strict";
// Reassemble a complete QR data stream for each individual JS segment.
// Decode it with the normal version-40 path, including the ECI bit parser.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const Parser = require('@zxing/library/cjs/core/qrcode/decoder/DecodedBitStreamParser').default;
const Version = require('@zxing/library/cjs/core/qrcode/decoder/Version').default;
const E = require('@zxing/library/cjs/core/common/CharacterSetECI').default;
const version = Version.getVersionForNumber(40);
const codes = [];
for (let e=0;e<900;e++) {
  try { E.getCharacterSetECIByValue(e); codes.push(e); } catch {}
}
for (const [a,b] of [[0,2],[1,3],[170,27]])
  assert.strictEqual(E.getCharacterSetECIByValue(a),E.getCharacterSetECIByValue(b));
function bits(x,n) {
  assert(x>=0 && x<(1<<n));
  return x.toString(2).padStart(n,'0');
}
function eci(e) {
  return '0111'+(e<128?bits(e,8):bits(e|32768,16));
}
function parse(bin) {
  const p = (bin+'0000').padEnd(Math.ceil((bin.length+4)/8)*8,'0');
  const data = Uint8Array.from(p.match(/.{8}/g),ch=>parseInt(ch,2));
  return Parser.decode(data,version,null,null).getText();
}
function segment(m,w) {
  const n = w.length;
  let result = bits(m,4)+(m===13?'0001':'')+bits(n,({1:14,2:13,4:16,8:12,13:12})[m]);
  if (m===1 || m===2) {
    const step=m===1?3:2;
    for (let i=0;i<n;i+=step) {
      const g=w.slice(i,i+step);
      const value=g.reduce((a,b)=>a*(m===1?10:45)+b,0);
      result+=bits(value,m===1?3*g.length+1:5*g.length+1);
    }
  } else for (const x of w) result+=bits(x,m===4?8:13);
  return result;
}
for (const e of codes) {
  let ans='';
  try { ans=parse(eci(e)+segment(4,[65])); } catch {}
  assert.equal(ans,[0,2,25,30].includes(e)?'':'A');
  const baseline=eci(20)+segment(4,[0x81,0x61]);
  assert.equal(parse(eci(e)+baseline),'∥');
  assert.equal(parse(eci(e)+segment(8,[])+baseline+segment(13,[])+eci(e)),'∥');
}
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const outputs=input.map(([m,e,w])=>{
  const bin=eci(e)+segment(m,w);
  try { return parse(bin); }
  catch (err) { assert(m===4 && [0,2,25,30].includes(e)); return null; }
});
process.stdout.write(JSON.stringify([codes,outputs]));
