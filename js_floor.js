"use strict";
// Exact JS decoding on no-ECI segments, plus necessary native-mode masks
// for the declared relaxation. All indices are raw payload byte offsets.
const fs = require("node:fs");
const E = require("@zxing/library/cjs/core/common/CharacterSetECI").default;
const U = require("@zxing/library/cjs/core/common/StringUtils").default;
const S = require("@zxing/library/cjs/core/util/StringEncoding").default;
const {text,hex} = JSON.parse(fs.readFileSync(0,"utf8"));
const raw = Buffer.from(hex,'hex');
const n = raw.length;
const assignments = [];
for (let i=0; i<900; ++i) {
  try { E.getCharacterSetECIByValue(i); assignments.push(i); } catch {}
}
const rejected=assignments.filter(i=>{
  try {new TextDecoder(E.getCharacterSetECIByValue(i).getName());return false;}
  catch {return true;}
});
const native = [[],[]];
for (let i=0; i<n; ++i) {
  const a = raw[i], b = raw[i+1];
  let k = null, h = null;
  if (((a>=0x81 && a<=0x9f) || (a>=0xe0 && a<=0xeb)) && b>=0x40 && b<=0xfc && b!==0x7f)
    k = S.decode(raw.subarray(i,i+2),U.SHIFT_JIS);
  if (((a>=0xa1 && a<=0xaa) || (a>=0xb0 && a<=0xfa)) && b>=0xa1 && b<=0xfe) {
    // JS uses the threshold 0x3bf on reassembled bytes. C++ uses 0xa00.
    const lead = a>=0xa5 && a<=0xaa ? a+5 : a;
    h = S.decode(Uint8Array.of(lead,b),U.GB2312);
  }
  native[0].push(k && text.includes(k) ? k : null);
  native[1].push(h && text.includes(h) ? h : null);
}

const dp = Array.from({length:n+1},()=>new Map());
dp[0].set(0,[0,0,0]);
function offer(i,j,out,bits) {
  for (const [p,c] of dp[i]) {
    if (!text.startsWith(out,p)) continue;
    const q=p+out.length;
    const best=dp[j].get(q) || [Infinity,Infinity,Infinity];
    dp[j].set(q,best.map((x,k)=>Math.min(x,c[k]+bits[k])));
  }
}
for (let i=0; i<n; ++i) {
  if (!dp[i].size) continue;
  let digits=true, alnum=true;
  for (let j=i+1; j<=n; ++j) {
    const data=raw.subarray(i,j);
    const m=j-i;
    const b=raw[j-1];
    digits=digits && 48<=b && b<=57;
    alnum=alnum && "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:".includes(String.fromCharCode(b));
    if (digits || alnum) {
      const a=digits ? 14+Math.ceil(10*m/3) : 13+Math.ceil(11*m/2);
      offer(i,j,data.toString("ascii"),[a,a+2,a+4]);
    }
    try {
      const out=S.decode(data,U.guessEncoding(data,null));
      offer(i,j,out,[12+8*m,20+8*m,20+8*m]);
    } catch {}
  }
  for (const [index,table] of native.entries()) {
    let out="";
    for (let j=i; j<n && table[j]; j+=2) {
      out+=table[j];
      const a=12+4*index+13*((j+2-i)/2);
      offer(i,j+2,out,[a,a+2,a+4]);
    }
  }
}
process.stdout.write(JSON.stringify({
  assignments,rejected,
  native:native.map(row=>row.map(Boolean)),
  implicit:dp[n].get(text.length) || null
}));
