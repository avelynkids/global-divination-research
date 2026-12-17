import assert from "node:assert/strict";
import {
  MAJOR_LUCK_RULE_VERSION,
  determineMajorLuckDirection,
  calculateMajorLuckPillars,
  convertJieIntervalToStartAge,
  findAdjacentJie,
  calculateMajorLuck
} from "../web/major-luck.mjs";

assert.equal(MAJOR_LUCK_RULE_VERSION,"sanming-tonghui-yuanhai-jie-interval-v0.1.0");
assert.equal(determineMajorLuckDirection({yearPillar:"甲子",sex:"male"}).direction,"forward");
assert.equal(determineMajorLuckDirection({yearPillar:"甲子",sex:"female"}).direction,"backward");
assert.equal(determineMajorLuckDirection({yearPillar:"乙丑",sex:"male"}).direction,"backward");
assert.equal(determineMajorLuckDirection({yearPillar:"乙丑",sex:"female"}).direction,"forward");
assert.equal(determineMajorLuckDirection({yearPillar:"甲子",sex:null}).status,"unavailable");
assert.throws(()=>determineMajorLuckDirection({yearPillar:"甲甲",sex:"male"}),RangeError);

const forward=calculateMajorLuckPillars({monthPillar:"庚戌",direction:"forward"});
const backward=calculateMajorLuckPillars({monthPillar:"庚戌",direction:"backward"});
assert.equal(forward.length,8);
assert.equal(forward[0].pillar,"辛亥");
assert.equal(backward[0].pillar,"己酉");
assert.equal(forward[7].duration_years,10);
assert.throws(()=>calculateMajorLuckPillars({monthPillar:"甲甲",direction:"forward"}),RangeError);

const DAY=86400000000n, HOUR=3600000000n;
const threeDays=convertJieIntervalToStartAge(3n*DAY);
assert.deepEqual([threeDays.years,threeDays.months,threeDays.days],[1,0,0]);
const oneDay=convertJieIntervalToStartAge(DAY);
assert.deepEqual([oneDay.years,oneDay.months,oneDay.days],[0,4,0]);
const oneDoubleHour=convertJieIntervalToStartAge(2n*HOUR);
assert.deepEqual([oneDoubleHour.years,oneDoubleHour.months,oneDoubleHour.days],[0,0,10]);
const example=convertJieIntervalToStartAge(5n*DAY+3n*HOUR);
assert.deepEqual([example.years,example.months,example.days],[1,9,0]);
assert.throws(()=>convertJieIntervalToStartAge(-1n),TypeError);

const events=[
 {term_name:"立春",instant_utc:"2022-02-04T08:50:00Z"},
 {term_name:"雨水",instant_utc:"2022-02-19T04:42:00Z"},
 {term_name:"驚蟄",instant_utc:"2022-03-05T14:44:00Z"}
];
const birth="2022-02-20T00:00:00Z";
assert.equal(findAdjacentJie({birthTimeUtc:birth,solarTermEvents:events,direction:"forward"}).term_name,"驚蟄");
assert.equal(findAdjacentJie({birthTimeUtc:birth,solarTermEvents:events,direction:"backward"}).term_name,"立春");
const exactBoundary=findAdjacentJie({birthTimeUtc:events[0].instant_utc,solarTermEvents:events,direction:"backward"});
assert.equal(exactBoundary.interval_microseconds,"0");
assert.equal(findAdjacentJie({birthTimeUtc:"2020-01-01T00:00:00Z",solarTermEvents:events,direction:"backward"}).status,"unavailable");

const full=calculateMajorLuck({
 yearPillar:"壬寅",monthPillar:"庚戌",sex:"male",
 birthTimeUtc:"2022-02-20T00:00:00Z",solarTermEvents:events
});
assert.equal(full.status,"candidate");
assert.equal(full.direction.direction,"backward");
assert.equal(full.major_luck_pillars[0].pillar,"己酉");
assert.ok(full.start_age);
const partial=calculateMajorLuck({yearPillar:"壬寅",monthPillar:"庚戌",sex:"male"});
assert.equal(partial.status,"partial");
assert.equal(partial.start_age,null);

console.log("PASS: major-luck direction, sexagenary sequence, exact Jie interval, traditional age conversion, boundary behavior, missing inputs and partial records.");
