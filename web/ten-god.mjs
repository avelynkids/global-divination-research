/**
 * Visible-heavenly-stem ten-god mapping.
 *
 * Scope: maps the day-master stem to each available pillar's visible stem.
 * It does not map hidden stems, branches, strength, structure (格局), or luck cycles.
 * The project's source collation for this mapping is still pending.
 */
export const TEN_GOD_RULE_VERSION = "visible_stem_ten_god_v1";

const STEMS = Object.freeze({
  "甲": Object.freeze({ element: "木", polarity: "陽" }),
  "乙": Object.freeze({ element: "木", polarity: "陰" }),
  "丙": Object.freeze({ element: "火", polarity: "陽" }),
  "丁": Object.freeze({ element: "火", polarity: "陰" }),
  "戊": Object.freeze({ element: "土", polarity: "陽" }),
  "己": Object.freeze({ element: "土", polarity: "陰" }),
  "庚": Object.freeze({ element: "金", polarity: "陽" }),
  "辛": Object.freeze({ element: "金", polarity: "陰" }),
  "壬": Object.freeze({ element: "水", polarity: "陽" }),
  "癸": Object.freeze({ element: "水", polarity: "陰" })
});

const GENERATES = Object.freeze({ 木: "火", 火: "土", 土: "金", 金: "水", 水: "木" });
const CONTROLS = Object.freeze({ 木: "土", 土: "水", 水: "火", 火: "金", 金: "木" });

export function tenGodForStems(dayMaster, targetStem) {
  if (!Object.hasOwn(STEMS, dayMaster)) throw new RangeError("dayMaster must be one of the ten heavenly stems");
  if (!Object.hasOwn(STEMS, targetStem)) throw new RangeError("targetStem must be one of the ten heavenly stems");
  const master = STEMS[dayMaster];
  const target = STEMS[targetStem];

  const samePolarity = master.polarity === target.polarity;
  if (master.element === target.element) return samePolarity ? "比肩" : "劫財";
  if (GENERATES[master.element] === target.element) return samePolarity ? "食神" : "傷官";
  if (CONTROLS[master.element] === target.element) return samePolarity ? "偏財" : "正財";
  if (CONTROLS[target.element] === master.element) return samePolarity ? "七殺" : "正官";
  if (GENERATES[target.element] === master.element) return samePolarity ? "偏印" : "正印";
  throw new Error("Unreachable stem relationship");
}

export function calculateVisibleStemTenGods(dayPillar, pillars = {}) {
  if (typeof dayPillar !== "string" || dayPillar.length !== 2 || !Object.hasOwn(STEMS, dayPillar[0])) {
    return {
      rule_version: TEN_GOD_RULE_VERSION,
      status: "day_master_unavailable",
      day_master: null,
      entries: ["year", "month", "day", "hour"].map(pillar => ({
        pillar, stem: null, ten_god: null, status: "unavailable"
      }))
    };
  }

  const dayMaster = dayPillar[0];
  const entries = ["year", "month", "day", "hour"].map(pillar => {
    const value = pillar === "day" ? dayPillar : pillars[pillar];
    const stem = typeof value === "string" && value.length === 2 && STEMS[value[0]]
      ? value[0]
      : null;
    return {
      pillar,
      stem,
      ten_god: stem ? tenGodForStems(dayMaster, stem) : null,
      status: stem ? "computed_visible_stem_only" : "unavailable"
    };
  });

  return {
    rule_version: TEN_GOD_RULE_VERSION,
    status: "candidate_source_review_pending",
    day_master: dayMaster,
    entries
  };
}
