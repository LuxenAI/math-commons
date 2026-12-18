// Exercise every width, join allowance and excess allowance offline.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const html = fs.readFileSync("out/direct-map.html", "utf8");
class Element {
    constructor() { this.children = []; this.attrs = {}; }
    append(c) { this.children.push(c); }
    replaceChildren() { this.children = []; }
    setAttribute(key, value) { this.attrs[key] = String(value); }
    querySelector(s) {
        assert.equal(s, "[aria-pressed=true]");
        const selected = this.children.flatMap(r => r.children.slice(1))
            .filter(c => c.children[0].attrs["aria-pressed"] === "true");
        assert.equal(selected.length, 1);
        return selected[0].children[0];
    }
    focus() {}
}
const nodes = Object.fromEntries([...html.matchAll(/ id="([a-z]+)"/g)].map(m => [m[1],new Element()]));
const tabs = ["1–9","10–26","27–40"].map(t => Object.assign(new Element(), {textContent:t}));
const document = {
    createElement: () => new Element(),
    getElementById: id => nodes[id],
    querySelectorAll: s => { assert.equal(s, "nav button"); return tabs; }
};
const [,code] = html.match(/<script>([\s\S]+)<\/script>/);
vm.runInNewContext(code,{document});
const expected = [
    ["— — — — — — — 910 889 881","433 425 398 390 390 369 361 361 361 361",292,287,283,283],
    ["— — — — — — — 930 909 901","475 467 434 426 410 389 381 381 381 381",315,315,315,315],
    ["— — — — — — — 934 913 905","477 469 440 432 414 393 385 385 385 385",321,317,319,317]
];
let count = 0;
for (let b=0; b<3; b++){
    tabs[b].onclick();
    const [two,three,lo,hi,pair,any] = expected[b];
    for(let row=0;row<10;row++){
        const values = ["—", two.split(" ")[row], three.split(" ")[row],
                        row<3?lo:hi, row<2?lo:row===2?pair:any];
        for(let col=0;col<5;col++){
            const item = nodes.grid.children[row].children[col+1].children[0];
            assert.equal(String(item.textContent), String(values[col]));
            if(values[col]==="—"){
                assert.equal(item.onclick,undefined);
                continue;
            }
            item.onclick();
            assert.equal(nodes.price.textContent, values[col]+" bits");
            assert.match(nodes.label.textContent,new RegExp(tabs[b].textContent));
            assert.match(nodes.hex.textContent,/^([0-9A-F]{2} )+[0-9A-F]{2}$/);
            for(const im of [nodes.bi,nodes.ei]) assert.match(im.src,/^data:image\/png;base64,iVBOR/);
            count++;
        }
    }
}
assert.equal(count,99);
console.log("All 150 cells checked, including 99 actionable prices");
