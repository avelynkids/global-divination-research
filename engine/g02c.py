"""Conservative G02-C purity/mixedness evaluation contract.

This module deliberately does not infer a purity/mixedness formula from examples.
Until an explicit rule is approved and implemented, valid source cases return
not_implemented (or undetermined when source/input evidence is incomplete).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal, Mapping

G02CStatus = Literal[
    "determined",
    "multiple_candidates",
    "undetermined",
    "insufficient_source",
    "insufficient_input",
    "rule_conflict",
    "not_implemented",
]

ALLOWED_STATUSES = {
    "determined",
    "multiple_candidates",
    "undetermined",
    "insufficient_source",
    "insufficient_input",
    "rule_conflict",
    "not_implemented",
}
SOURCE_ORIGINS = {
    "NTL_primary_scan",
    "other_edition",
    "secondary_transcription",
    "constructed_test",
}


@dataclass(frozen=True)
class G02CInput:
    """Facts explicitly recorded by a source; no inferred chart fields."""

    day_master: str | None
    month_branch: str | None
    visible_stems: tuple[str, ...] = ()
    source_relation: str | None = None
    witness_id: str | None = None
    case_id: str | None = None
    case_origin: str = "other_edition"
    printed_page: str | None = None
    pdf_page_1_based: int | None = None
    transcription_status: str = "machine_supported"
    missing_facts: tuple[str, ...] = ()


@dataclass(frozen=True)
class G02CResult:
    module: str = "G02-C"
    module_version: str = "0.2.0"
    status: G02CStatus = "undetermined"
    classification: str | None = None
    candidate_classifications: tuple[str, ...] = ()
    rule_refs: tuple[str, ...] = ()
    source_refs: tuple[str, ...] = ()
    case_refs: tuple[str, ...] = ()
    reason_codes: tuple[str, ...] = ()
    uncertainties: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()
    trace: tuple[Mapping[str, Any], ...] = ()

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        # Stable JSON-friendly collections.
        for key in (
            "candidate_classifications", "rule_refs", "source_refs",
            "case_refs", "reason_codes", "uncertainties", "limitations",
        ):
            result[key] = list(result[key])
        result["trace"] = [dict(item) for item in result["trace"]]
        return result


def evaluate_g02c(
    facts: G02CInput,
    *,
    approved_rule_ids: tuple[str, ...] = (),
) -> G02CResult:
    """Return a conservative status; no pure/mixed formula is currently approved.

    The argument approved_rule_ids is an explicit versioned-rule gate, not a
    way to activate candidate propositions. No G02-C rule evaluator has yet
    been approved/registered in this module.
    """
    if facts.case_origin not in SOURCE_ORIGINS:
        raise ValueError(f"Unsupported case_origin: {facts.case_origin!r}")

    source_refs = (facts.witness_id,) if facts.witness_id else ()
    case_refs = (facts.case_id,) if facts.case_id else ()
    trace = ({
        "step": "input_validation",
        "case_origin": facts.case_origin,
        "witness_id": facts.witness_id,
        "transcription_status": facts.transcription_status,
        "approved_rule_ids": list(approved_rule_ids),
    },)

    if facts.transcription_status in {"machine_uncertain", "not_extracted"}:
        return G02CResult(
            status="insufficient_source",
            source_refs=source_refs,
            case_refs=case_refs,
            reason_codes=("SOURCE_TEXT_NOT_RELIABLE",),
            uncertainties=("來源文字未達機器辨讀門檻或尚未擷取。",),
            trace=trace,
        )

    missing = list(facts.missing_facts)
    if not facts.day_master:
        missing.append("day_master")
    if not facts.month_branch:
        missing.append("month_branch")
    if not facts.visible_stems:
        missing.append("visible_stems")
    if missing:
        return G02CResult(
            status="insufficient_input",
            source_refs=source_refs,
            case_refs=case_refs,
            reason_codes=("REQUIRED_INPUT_MISSING",),
            uncertainties=tuple(f"缺少：{name}" for name in sorted(set(missing))),
            trace=trace,
        )

    if not facts.witness_id or not facts.printed_page or not facts.pdf_page_1_based:
        return G02CResult(
            status="insufficient_source",
            source_refs=source_refs,
            case_refs=case_refs,
            reason_codes=("SOURCE_LOCATOR_INCOMPLETE",),
            uncertainties=("來源見證或頁面定位資料不完整。",),
            trace=trace,
        )

    # Candidate propositions are intentionally not executable. There are
    # currently no approved G02-C rule IDs or evaluator implementations.
    return G02CResult(
        status="not_implemented",
        source_refs=source_refs,
        case_refs=case_refs,
        rule_refs=tuple(approved_rule_ids),
        reason_codes=("NO_APPROVED_G02C_RULE_IMPLEMENTATION",),
        uncertainties=("「相得／不相謀／得其當」尚未形成充分且可重現的判定條件。",),
        limitations=(
            "不得以單一五行生剋方向直接分類純／雜。",
            "未提供的藏干、會支、司令及旺衰資訊不作推定。",
            "原典案例標籤不是本引擎計算結果。",
        ),
        trace=trace + ({
            "step": "rule_gate",
            "approved_rule_ids": list(approved_rule_ids),
            "registered_rule_implementations": [],
            "decision": "not_implemented",
        },),
    )
