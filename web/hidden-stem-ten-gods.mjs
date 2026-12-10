import { getHiddenStems, HIDDEN_STEMS_DATA_VERSION, HIDDEN_STEMS_SOURCE } from "./hidden-stems.mjs";
import { tenGodForStems, TEN_GOD_RULE_VERSION } from "./ten-god.mjs";

export const HIDDEN_STEM_TEN_GOD_RULE_VERSION = "hidden_stem_ten_god_derived_v1";

const PILLAR_KEYS = Object.freeze(["year", "month", "day", "hour"]);

function isValidPillar(value) {
  return typeof value === "string" && value.length === 2;
}

export function calculateHiddenStemTenGods(dayPillar, pillars = {}) {
  const dayMaster = isValidPillar(dayPillar) ? dayPillar[0] : null;
  const dayMasterAvailable = dayMaster !== null && /^[甲乙丙丁戊己庚辛壬癸]$/.test(dayMaster);

  const entries = PILLAR_KEYS.map(pillar => {
    const value = pillar === "day" ? dayPillar : pillars[pillar];
    if (!isValidPillar(value)) {
      return {
        pillar,
        branch: null,
        hidden_stems: [],
        entries: [],
        status: "pillar_unavailable"
      };
    }

    const branch = value[1];
    let hiddenStems;
    try {
      hiddenStems = getHiddenStems(branch);
    } catch {
      return {
        pillar,
        branch,
        hidden_stems: [],
        entries: [],
        status: "invalid_pillar_branch"
      };
    }

    if (!dayMasterAvailable) {
      return {
        pillar,
        branch,
        hidden_stems: hiddenStems,
        entries: hiddenStems.map(stem => ({ stem, ten_god: null, status: "day_master_unavailable" })),
        status: "day_master_unavailable"
      };
    }

    return {
      pillar,
      branch,
      hidden_stems: hiddenStems,
      entries: hiddenStems.map(stem => ({
        stem,
        ten_god: tenGodForStems(dayMaster, stem),
        status: "derived_candidate"
      })),
      status: "derived_candidate"
    };
  });

  return {
    rule_version: HIDDEN_STEM_TEN_GOD_RULE_VERSION,
    status: "candidate_source_review_pending",
    day_master: dayMasterAvailable ? dayMaster : null,
    hidden_stem_data_version: HIDDEN_STEMS_DATA_VERSION,
    hidden_stem_source_witness_id: HIDDEN_STEMS_SOURCE.witness_id,
    ten_god_mapping_rule_version: TEN_GOD_RULE_VERSION,
    derivation_note: "藏干依指定文本見證歌訣映射；十神標籤由既有天干十神映射函式依日主機械衍生。此衍生層仍待十神規則來源審查。",
    entries
  };
}
