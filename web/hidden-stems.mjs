export const HIDDEN_STEMS_DATA_VERSION = "hidden-stems-nlc-witness-v1";

export const HIDDEN_STEMS_SOURCE = Object.freeze({
  witness_id: "NLC416-15jh007754-99036",
  title: "淵海子平 子平真詮",
  section: "評註淵海子平卷一",
  printed_page: "三六",
  pdf_page: 54,
  publisher: "文明書局",
  publication_date: "[192-?]（館藏目錄未詳）",
  holding_institution: "中國國家圖書館",
  catalog_url: "https://commons.wikimedia.org/wiki/File:NLC416-15jh007754-99036_淵海子平_子平真詮.pdf",
  scan_page_url: "https://upload.wikimedia.org/wikipedia/commons/1/11/NLC416-15jh007754-99036_%E6%B7%B5%E6%B5%B7%E5%AD%90%E5%B9%B3_%E5%AD%90%E5%B9%B3%E7%9C%9F%E8%A9%AE.pdf#page=54",
  transcription_basis: "原刻掃描頁面目視核對；PDF文字層僅作輔助",
  status: "single_witness_transcribed_not_cross_edition_collated"
});

export const HIDDEN_STEMS_VERSE =
  "子宮癸水在其中，丑癸辛金己土同，寅宮甲木兼丙戊，卯宮乙木獨相逢，辰藏乙戊三分癸，巳中庚金丙戊叢，午宮丁火并己土，未宮乙己丁共宗，申位庚金壬水戊，酉宮辛金獨豐隆，戌宮辛金及丁戊，亥藏壬甲是真蹤。";

// This order records the sequence in the cited verse only.
// It does not encode dominance,司令日數, strength, or格局取用 priority.
const STEMS_BY_BRANCH = Object.freeze({
  "子": ["癸"],
  "丑": ["癸", "辛", "己"],
  "寅": ["甲", "丙", "戊"],
  "卯": ["乙"],
  "辰": ["乙", "戊", "癸"],
  "巳": ["庚", "丙", "戊"],
  "午": ["丁", "己"],
  "未": ["乙", "己", "丁"],
  "申": ["庚", "壬", "戊"],
  "酉": ["辛"],
  "戌": ["辛", "丁", "戊"],
  "亥": ["壬", "甲"]
});

export const EARTHLY_BRANCHES = Object.freeze(Object.keys(STEMS_BY_BRANCH));

export function getHiddenStems(branch) {
  if (!Object.hasOwn(STEMS_BY_BRANCH, branch)) {
    throw new RangeError("branch must be one of the twelve earthly branches");
  }
  return [...STEMS_BY_BRANCH[branch]];
}

export function getHiddenStemRecord(branch) {
  return {
    branch,
    hidden_stems: getHiddenStems(branch),
    sequence_semantics: "order_in_source_verse_only",
    source_witness_id: HIDDEN_STEMS_SOURCE.witness_id,
    data_version: HIDDEN_STEMS_DATA_VERSION
  };
}
