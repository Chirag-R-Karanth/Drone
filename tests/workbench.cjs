const assert = require("node:assert/strict");
const fs = require("node:fs");
const {totals,steps,parts} = require("../docs/workbench.js");
assert.equal(totals([]),0);
assert.equal(totals(parts.map(()=>1)),parts.reduce((n,p)=>n+p[1],0));
assert.equal(totals([0,0,0,0,100.01]),400.04);
for(const [drawing] of steps) assert.ok(fs.existsSync("docs/"+drawing+".svg"));
