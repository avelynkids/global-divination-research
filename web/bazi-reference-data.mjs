export const BAZI_REFERENCE_DATA_VERSION = "ziping-foundational-reference-v1.0.0";
export const BAZI_REFERENCE_DATA_STATUS = "traditional_reference_candidate";
export const REFERENCE_SOURCES = Object.freeze({
  fiveElementsAndBranches: { title:"《三命通會》", author:"明・萬民英", section:"卷一〈論五行生剋〉、卷二〈論地支〉", url:"https://zh.wikisource.org/zh-hant/三命通會/卷一" },
  nayin: { title:"《三命通會》", author:"明・萬民英", section:"卷一〈總論納音〉、〈論納音取象〉、〈釋六十甲子性質吉凶〉", url:"https://zh.wikisource.org/zh-hant/三命通會/卷一" },
  xunKong: { title:"《三命通會》", author:"明・萬民英", section:"卷三〈論空亡〉", url:"https://zh.wikisource.org/zh-hant/三命通會/卷三" },
  twelveGrowth: { title:"《三命通會》", author:"明・萬民英", section:"卷二〈論天干陰陽生死〉、〈論五行旺相休囚死並寄生十二宮〉", url:"https://zh.wikisource.org/zh-hant/三命通會/卷二" }
});
export const HEAVENLY_STEMS = Object.freeze([
  {stem:"甲",element:"木",polarity:"陽"},{stem:"乙",element:"木",polarity:"陰"},
  {stem:"丙",element:"火",polarity:"陽"},{stem:"丁",element:"火",polarity:"陰"},
  {stem:"戊",element:"土",polarity:"陽"},{stem:"己",element:"土",polarity:"陰"},
  {stem:"庚",element:"金",polarity:"陽"},{stem:"辛",element:"金",polarity:"陰"},
  {stem:"壬",element:"水",polarity:"陽"},{stem:"癸",element:"水",polarity:"陰"}
]);
export const EARTHLY_BRANCHES = Object.freeze([
  {branch:"子",element:"水",polarity:"陽"},{branch:"丑",element:"土",polarity:"陰"},
  {branch:"寅",element:"木",polarity:"陽"},{branch:"卯",element:"木",polarity:"陰"},
  {branch:"辰",element:"土",polarity:"陽"},{branch:"巳",element:"火",polarity:"陰"},
  {branch:"午",element:"火",polarity:"陽"},{branch:"未",element:"土",polarity:"陰"},
  {branch:"申",element:"金",polarity:"陽"},{branch:"酉",element:"金",polarity:"陰"},
  {branch:"戌",element:"土",polarity:"陽"},{branch:"亥",element:"水",polarity:"陰"}
]);
export const SIXTY_JIAZI = Object.freeze([
  ["甲子","海中金","金"],["乙丑","海中金","金"],["丙寅","爐中火","火"],["丁卯","爐中火","火"],
  ["戊辰","大林木","木"],["己巳","大林木","木"],["庚午","路旁土","土"],["辛未","路旁土","土"],
  ["壬申","劍鋒金","金"],["癸酉","劍鋒金","金"],["甲戌","山頭火","火"],["乙亥","山頭火","火"],
  ["丙子","澗下水","水"],["丁丑","澗下水","水"],["戊寅","城頭土","土"],["己卯","城頭土","土"],
  ["庚辰","白蠟金","金"],["辛巳","白蠟金","金"],["壬午","楊柳木","木"],["癸未","楊柳木","木"],
  ["甲申","井泉水","水"],["乙酉","井泉水","水"],["丙戌","屋上土","土"],["丁亥","屋上土","土"],
  ["戊子","霹靂火","火"],["己丑","霹靂火","火"],["庚寅","松柏木","木"],["辛卯","松柏木","木"],
  ["壬辰","長流水","水"],["癸巳","長流水","水"],["甲午","沙中金","金"],["乙未","沙中金","金"],
  ["丙申","山下火","火"],["丁酉","山下火","火"],["戊戌","平地木","木"],["己亥","平地木","木"],
  ["庚子","壁上土","土"],["辛丑","壁上土","土"],["壬寅","金箔金","金"],["癸卯","金箔金","金"],
  ["甲辰","覆燈火","火"],["乙巳","覆燈火","火"],["丙午","天河水","水"],["丁未","天河水","水"],
  ["戊申","大驛土","土"],["己酉","大驛土","土"],["庚戌","釵釧金","金"],["辛亥","釵釧金","金"],
  ["壬子","桑柘木","木"],["癸丑","桑柘木","木"],["甲寅","大溪水","水"],["乙卯","大溪水","水"],
  ["丙辰","沙中土","土"],["丁巳","沙中土","土"],["戊午","天上火","火"],["己未","天上火","火"],
  ["庚申","石榴木","木"],["辛酉","石榴木","木"],["壬戌","大海水","水"],["癸亥","大海水","水"]
].map(([pillar,nayin,element],index)=>Object.freeze({index,pillar,nayin,element,source:"sanming_tonghui_vol1"})));
export const SIX_XUN_KONG = Object.freeze([
  {xun:"甲子旬",start:"甲子",end:"癸酉",emptyBranches:["戌","亥"]},
  {xun:"甲戌旬",start:"甲戌",end:"癸未",emptyBranches:["申","酉"]},
  {xun:"甲申旬",start:"甲申",end:"癸巳",emptyBranches:["午","未"]},
  {xun:"甲午旬",start:"甲午",end:"癸卯",emptyBranches:["辰","巳"]},
  {xun:"甲辰旬",start:"甲辰",end:"癸丑",emptyBranches:["寅","卯"]},
  {xun:"甲寅旬",start:"甲寅",end:"癸亥",emptyBranches:["子","丑"]}
].map(Object.freeze));
export const TWELVE_GROWTH_STAGES = Object.freeze(["長生","沐浴","冠帶","臨官","帝旺","衰","病","死","墓","絕","胎","養"]);
const GROWTH_STARTS = Object.freeze({
  "甲":["亥",1],"乙":["午",-1],"丙":["寅",1],"丁":["酉",-1],"戊":["寅",1],
  "己":["酉",-1],"庚":["巳",1],"辛":["子",-1],"壬":["申",1],"癸":["卯",-1]
});
const BRANCHES = EARTHLY_BRANCHES.map(({branch})=>branch);
export const TWELVE_GROWTH_TABLE = Object.freeze(Object.fromEntries(
  Object.entries(GROWTH_STARTS).map(([stem,[start,direction]])=>{
    const startIndex=BRANCHES.indexOf(start);
    return [stem,Object.freeze(TWELVE_GROWTH_STAGES.map((stage,offset)=>Object.freeze({
      stage,branch:BRANCHES[(startIndex+direction*offset+12)%12]
    })))];
  })
));
export function getStemAttributes(stem){const r=HEAVENLY_STEMS.find(x=>x.stem===stem);if(!r)throw new RangeError("Unknown heavenly stem");return {...r};}
export function getBranchAttributes(branch){const r=EARTHLY_BRANCHES.find(x=>x.branch===branch);if(!r)throw new RangeError("Unknown earthly branch");return {...r};}
export function getNayin(pillar){const r=SIXTY_JIAZI.find(x=>x.pillar===pillar);if(!r)throw new RangeError("Unknown sexagenary pillar");return {...r};}
export function getXunKong(pillar){const i=SIXTY_JIAZI.findIndex(x=>x.pillar===pillar);if(i<0)throw new RangeError("Unknown sexagenary pillar");const r=SIX_XUN_KONG[Math.floor(i/10)];return {...r,emptyBranches:[...r.emptyBranches]};}
export function getTwelveGrowthStage(stem,branch){const row=TWELVE_GROWTH_TABLE[stem];if(!row)throw new RangeError("Unknown heavenly stem");const r=row.find(x=>x.branch===branch);if(!r)throw new RangeError("Unknown earthly branch");return {...r};}
