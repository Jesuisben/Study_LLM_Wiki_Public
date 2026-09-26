from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _ok(condition: bool, message: str, reasons: list[str]) -> None:
    if not condition:
        reasons.append(message)


def _required_slots(case: dict, reasons: list[str]) -> None:
    req = set(case.get("required_slots", []))
    present = set(case.get("present_slots", []))
    missing = req - present
    _ok(not missing, "missing_required_slots:" + ",".join(sorted(missing)), reasons)


def _candidate_voice(case: dict, reasons: list[str]) -> None:
    _ok(not case.get("coach_meta_in_answer", False), "candidate_voice_meta", reasons)
    _ok(not case.get("internal_bookkeeping_visible", False), "internal_bookkeeping_visible", reasons)


def _answer_shape(case: dict, reasons: list[str]) -> None:
    shape = case.get("answer_shape")
    if shape == "DIRECT_ANSWER":
        _ok(case.get("first_sentence_direct") is True, "direct_answer_missing", reasons)
        _ok(not case.get("forced_behavioral_pattern", False), "forced_behavioral_pattern", reasons)
    if shape == "SELF_INTRO_FLEX":
        _ok(case.get("self_intro_axis_count", 1) == 1, "self_intro_multiple_axes", reasons)
        _ok(case.get("self_intro_self_contained", False) is True, "self_intro_not_self_contained", reasons)
        _ok(not case.get("forced_behavioral_pattern", False), "forced_behavioral_pattern", reasons)


def _semantic_review_attestation(case: dict, reasons: list[str]) -> None:
    review = case.get("semantic_review")
    _ok(isinstance(review, dict), "semantic_review_missing", reasons)
    if not isinstance(review, dict):
        return
    _ok(review.get("raw_answer_reviewed") is True, "raw_answer_not_reviewed", reasons)
    _ok(review.get("review_independent") is True, "semantic_review_not_independent", reasons)
    _ok(review.get("review_complete") is True, "semantic_review_incomplete", reasons)


def _coherence(case: dict, reasons: list[str]) -> None:
    semantic = case.get("semantic_coherence", {})
    _ok(isinstance(semantic, dict), "semantic_coherence_missing", reasons)
    if not isinstance(semantic, dict):
        return
    required = {
        "answer_shape",
        "sentence_count",
        "adjacent_relations",
        "relation_coverage_complete",
        "forced_behavioral_pattern",
    }
    _ok(required.issubset(set(semantic)), "semantic_coherence_incomplete", reasons)
    if not required.issubset(set(semantic)):
        return

    shape = semantic.get("answer_shape")
    _ok(shape == case.get("answer_shape"), "coherence_answer_shape_mismatch", reasons)
    sentence_count = semantic.get("sentence_count")
    _ok(isinstance(sentence_count, int) and sentence_count >= 1, "invalid_sentence_count", reasons)
    adjacent = semantic.get("adjacent_relations")
    _ok(isinstance(adjacent, list), "adjacent_relations_missing", reasons)
    _ok(semantic.get("relation_coverage_complete") is True, "relation_coverage_incomplete", reasons)

    allowed = {
        "SUPPORT_EVIDENCE",
        "REASON_EXPLANATION",
        "CHRONOLOGY_ACTION_SEQUENCE",
        "CONTRAST_TRANSITION",
        "RESULT_CURRENT_PRACTICE",
        "REQUIRED_SLOT_TRANSITION",
        "UNRELATED",
    }
    if isinstance(adjacent, list) and isinstance(sentence_count, int) and sentence_count >= 1:
        expected_relations = sentence_count - 1
        _ok(len(adjacent) == expected_relations, "adjacent_relation_pair_coverage_incomplete", reasons)
        _ok(all(rel in allowed for rel in adjacent), "invalid_adjacent_relation", reasons)
        _ok("UNRELATED" not in adjacent, "adjacent_sentence_jump", reasons)
    _ok(semantic.get("forced_behavioral_pattern") is False, "forced_behavioral_pattern", reasons)

    if shape == "BEHAVIORAL_EVIDENCE":
        _ok(semantic.get("evidence_relevant") is True, "behavioral_evidence_not_relevant", reasons)
        included = semantic.get("current_practice_included")
        _ok(isinstance(included, bool), "current_practice_included_missing", reasons)
        if included is True:
            _ok(semantic.get("current_practice_relevant") is True, "current_practice_not_relevant", reasons)


def _referential_clarity(case: dict, reasons: list[str]) -> None:
    clarity = case.get("referential_clarity", {})
    _ok(isinstance(clarity, dict), "referential_clarity_missing", reasons)
    if not isinstance(clarity, dict):
        return
    omitted = clarity.get("omitted_subject_or_object")
    ambiguity = clarity.get("referential_ambiguity")
    _ok(isinstance(omitted, bool), "omitted_subject_or_object_missing", reasons)
    _ok(isinstance(ambiguity, bool), "referential_ambiguity_missing", reasons)
    if ambiguity is True:
        _ok(False, "referential_ambiguity", reasons)
    # Natural Korean omission by itself is explicitly allowed.
    if omitted is True and ambiguity is False:
        return


def _causal_attribution(case: dict, reasons: list[str]) -> None:
    causal = case.get("causal_attribution", {})
    _ok(isinstance(causal, dict), "causal_attribution_missing", reasons)
    if not isinstance(causal, dict):
        return
    required = {
        "direct_causal_claim",
        "causal_support",
        "co_occurring_facts",
        "neutral_parallel",
    }
    _ok(required.issubset(set(causal)), "causal_attribution_incomplete", reasons)
    if not required.issubset(set(causal)):
        return

    direct = causal.get("direct_causal_claim")
    support = causal.get("causal_support")
    co_occurring = causal.get("co_occurring_facts")
    neutral = causal.get("neutral_parallel")
    _ok(isinstance(direct, bool), "direct_causal_claim_invalid", reasons)
    _ok(support in {"SOURCE_OR_USER_CONFIRMED", "NONE"}, "causal_support_invalid", reasons)
    _ok(isinstance(co_occurring, bool), "co_occurring_facts_invalid", reasons)
    _ok(isinstance(neutral, bool), "neutral_parallel_invalid", reasons)

    if direct is True:
        _ok(support == "SOURCE_OR_USER_CONFIRMED", "unsupported_causal_claim", reasons)
    if co_occurring is True and direct is False:
        _ok(neutral is True, "co_occurrence_not_neutralized", reasons)


def _narrative_role(case: dict, reasons: list[str]) -> None:
    narrative = case.get("narrative_role", {})
    _ok(isinstance(narrative, dict), "narrative_role_missing", reasons)
    if not isinstance(narrative, dict):
        return
    _ok(bool(narrative.get("primary_role")), "primary_narrative_role_missing", reasons)
    _ok(narrative.get("reused_full_narrative") is not True, "full_narrative_reused", reasons)
    # Short factual reuse is allowed if fact consistency is preserved.
    if narrative.get("fact_reused") is True:
        _ok(narrative.get("fact_consistent") is True, "reused_fact_inconsistent", reasons)


def _coverage(case: dict, reasons: list[str]) -> None:
    cov = case.get("coverage", {})
    _ok(cov.get("material_omission", False) is False, "material_omission", reasons)
    _ok(cov.get("academy_trace_complete", True) is True, "academy_trace_incomplete", reasons)
    _ok(cov.get("merged_guidance_preserved", True) is True, "merged_guidance_lost", reasons)
    _ok(cov.get("representative_source_exact", True) is True, "synthetic_representative_question", reasons)


def _artifact(case: dict, reasons: list[str]) -> None:
    art = case.get("artifacts")
    if not art:
        return
    md_approved = art.get("markdown_approved") is True
    pdf_generated = art.get("pdf_generated") is True
    pdf_reviewed = art.get("pdf_reviewed") is True
    docx_generated = art.get("docx_generated") is True
    canonical_changed = art.get("canonical_changed_after_derivatives") is True
    regenerated = art.get("derivatives_regenerated_after_change") is True
    _ok((not pdf_generated) or md_approved, "pdf_before_markdown_approval", reasons)
    _ok((not docx_generated) or pdf_reviewed, "docx_before_pdf_review", reasons)
    if canonical_changed and (pdf_generated or docx_generated):
        _ok(regenerated, "stale_derived_artifact", reasons)


def evaluate(case: dict) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    _required_slots(case, reasons)
    _candidate_voice(case, reasons)
    _answer_shape(case, reasons)
    _semantic_review_attestation(case, reasons)
    _coherence(case, reasons)
    _referential_clarity(case, reasons)
    _causal_attribution(case, reasons)
    _narrative_role(case, reasons)
    _coverage(case, reasons)
    _artifact(case, reasons)
    return not reasons, reasons


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("cases")
    args = p.parse_args()
    data = json.loads(Path(args.cases).read_text(encoding="utf-8"))
    failures: list[str] = []
    for case in data:
        got, reasons = evaluate(case)
        expected = case["expected"] == "PASS"
        if got != expected:
            failures.append(f"{case['id']}: expected={case['expected']} got={'PASS' if got else 'FAIL'} reasons={reasons}")
    if failures:
        print("FAIL")
        for line in failures:
            print(line)
        return 1
    print(f"PASS: {len(data)} behavior cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
