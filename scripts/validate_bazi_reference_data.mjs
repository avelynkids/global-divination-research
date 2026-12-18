import assert from "node:assert/strict";
import {BAZI_REFERENCE_DATA_VERSION,HEAVENLY_STEMS,EARTHLY_BRANCHES,SIXTY_JIAZI,SIX_XUN_KONG,TWELVE_GROWTH_STAGES,TWELVE_GROWTH_TABLE,getStemAttributes,getBranchAttributes,getNayin,getXunKong,getTwelveGrowthStage,calculateSurfaceFiveElementOccurrences,SURFACE_FIVE_ELEMENT_RULE_VERSION} from "../web/bazi-reference-data.mjs";
assert.equal(BAZI_REFERENCE_DATA_VERSION,"ziping-foundational-reference-v1.0.0");
assert.equal(HEAVENLY_STEMS.length,10);assert.equal(EARTHLY_BRANCHES.length,12);
assert.equal(SIXTY_JIAZI.length,60);assert.equal(new Set(SIXTY_JIAZI.map(x=>x.pillar)).size,60);
assert.equal(SIX_XUN_KONG.length,6);
assert.deepEqual(TWELVE_GROWTH_STAGES,["長生","沐浴","冠帶","臨官","帝旺","衰","病","死","墓","絕","胎","養"]);
for(const [i,x] of HEAVENLY_STEMS.entries()){assert.equal(x.polarity,i%2===0?"陽":"陰");assert.ok(["木","火","土","金","水"].includes(x.element));}
for(const [i,x] of EARTHLY_BRANCHES.entries()){assert.equal(x.polarity,i%2===0?"陽":"陰");assert.ok(["木","火","土","金","水"].includes(x.element));}
assert.equal(getStemAttributes("甲").element,"木");assert.equal(getBranchAttributes("子").element,"水");
assert.equal(getNayin("甲子").nayin,"海中金");assert.equal(getNayin("壬寅").nayin,"金箔金");assert.equal(getNayin("癸亥").nayin,"大海水");
const empty=[["戌","亥"],["申","酉"],["午","未"],["辰","巳"],["寅","卯"],["子","丑"]];
for(let x=0;x<6;x++){const rows=SIXTY_JIAZI.slice(x*10,x*10+10);assert.equal(rows[0].pillar,SIX_XUN_KONG[x].start);assert.equal(rows[9].pillar,SIX_XUN_KONG[x].end);assert.deepEqual(SIX_XUN_KONG[x].emptyBranches,empty[x]);for(const row of rows)assert.equal(getXunKong(row.pillar).xun,SIX_XUN_KONG[x].xun);}
assert.deepEqual(getTwelveGrowthStage("甲","亥"),{stage:"長生",branch:"亥"});
assert.deepEqual(getTwelveGrowthStage("乙","午"),{stage:"長生",branch:"午"});
assert.deepEqual(getTwelveGrowthStage("甲","子"),{stage:"沐浴",branch:"子"});
assert.deepEqual(getTwelveGrowthStage("乙","巳"),{stage:"沐浴",branch:"巳"});
assert.deepEqual(getTwelveGrowthStage("癸","卯"),{stage:"長生",branch:"卯"});
assert.deepEqual(getTwelveGrowthStage("戊","寅"),{stage:"長生",branch:"寅"});
for(const [stem,row] of Object.entries(TWELVE_GROWTH_TABLE)){assert.equal(row.length,12,stem);assert.equal(new Set(row.map(x=>x.branch)).size,12,stem);assert.deepEqual(row.map(x=>x.stage),TWELVE_GROWTH_STAGES,stem);}
for(const fn of [()=>getStemAttributes("子"),()=>getBranchAttributes("甲"),()=>getNayin("甲甲"),()=>getXunKong("甲甲"),()=>getTwelveGrowthStage("甲","甲")])assert.throws(fn,RangeError);


assert.equal(SURFACE_FIVE_ELEMENT_RULE_VERSION,"surface-five-element-occurrence-v1");
const surface=calculateSurfaceFiveElementOccurrences({year:"壬寅",month:"庚戌",day:"丙申",hour:"甲午"});
assert.equal(surface.status,"complete");assert.equal(surface.total_occurrences,8);
assert.deepEqual(surface.counts,{"木":2,"火":2,"土":1,"金":2,"水":1});
assert.equal(surface.entries.length,4);
const partialSurface=calculateSurfaceFiveElementOccurrences({year:"壬寅",month:"庚戌",day:"丙申",hour:null});
assert.equal(partialSurface.status,"partial");assert.equal(partialSurface.known_pillar_count,3);
assert.equal(partialSurface.total_occurrences,6);assert.equal(partialSurface.counts["木"],1);
assert.equal(calculateSurfaceFiveElementOccurrences({}).status,"unavailable");
assert.throws(()=>calculateSurfaceFiveElementOccurrences({year:"甲甲"}),RangeError);
console.log("PASS: stems/branches, 60 Jiazi Nayin, six xun-kong groups, and ten-stem twelve-growth tables.");
