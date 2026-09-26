#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import re

DOMAIN_STATES = {"ACCUMULATING", "CURRENT", "STALE_AFTER_NEW_COMPANY"}
FINAL_STATES = {"NOT_BUILT", "CURRENT", "STALE_AFTER_NEW_COMPANY"}
ALLOWED_PERSISTED_STATE_PAIRS = {
    ("ACCUMULATING", "NOT_BUILT"),
    ("CURRENT", "CURRENT"),
    ("STALE_AFTER_NEW_COMPANY", "STALE_AFTER_NEW_COMPANY"),
}

REQUIRED_METADATA_LABELS = (
    "Master Schema",
    "Analysis Standard Version",
    "Master Revision",
    "문서 상태",
    "마지막 업데이트",
    "현재 분석 완료 회사 수",
    "마지막 회사 ID",
    "다음 회사 ID",
    "전체 최종비교 상태",
    "전체 최종비교 마지막 갱신 시점",
)

INDEX_REQUIRED_COLUMNS = (
    "ID",
    "회사명",
    "모집 직무",
    "고용형태",
    "실제 근무지",
    "잠정/최종 평가",
    "상세분석 상태",
    "최종비교 반영 여부",
)

FINAL_COMPARISON_REQUIRED_COLUMNS = (
    "지원순위",
    "입사순위",
    "회사명",
    "직무",
    "실제 개발업무",
    "직무 적합도",
    "성장성",
    "2~3년 경력가치",
    "회사 안정성",
    "고용형태",
    "정규직+수습 적합도",
    "연봉/복지",
    "상주/파견",
    "출퇴근",
    "핵심 장점",
    "핵심 위험",
    "최종등급",
)

ACTIVE_FINAL_BEGIN = "<!-- CA-ACTIVE-FINAL-RESULT-SET:BEGIN -->"
ACTIVE_FINAL_END = "<!-- CA-ACTIVE-FINAL-RESULT-SET:END -->"
FINAL_REQUIRED_HEADINGS = [
    "# 전체 최종 비교",
    "# 지원 우선순위",
    "# 합격했을 때 입사 우선순위",
    "# 최종등급 및 회사 전체 반영 상태",
    "# 최종 실전 요약본",
    "# 마지막 1페이지 초압축본",
]

PLACEHOLDER_ONLY_LINES = {
    "todo", "tbd", "tba", "n/a", "na", "placeholder",
    "작성 예정", "미작성", "추후 작성", "내용 작성 예정", "준비 중",
}
FINAL_GRADES = {"적극 지원", "지원 추천", "조건부 지원", "우선순위 낮음", "비추천"}

RISK_SEMANTIC_ANCHORS = {
    "개발", "유지보수", "운영", "고객", "상주", "파견", "출장", "외근", "근무지",
    "정규직", "전환", "수습", "인턴", "계약", "고용", "급여", "연봉", "복지",
    "야근", "업무강도", "퇴사", "근속", "개발문화", "사수", "코드리뷰", "레거시",
    "경력", "성장", "안정", "출퇴근", "조건", "확인", "위험", "리스크", "불확실",
    "구조조정", "인수", "합병", "분사", "매각", "매출", "조직", "규제", "업황",
}

ACTION_SEMANTIC_ANCHORS = {
    "지원", "확인", "문의", "준비", "면접", "비교", "검토", "연락", "제출", "체크",
    "조사", "신청", "보류", "질문", "검증", "업데이트", "정리", "재검토", "지원서",
}

PRACTICAL_SUMMARY_ALIASES = {
    "전체 회사 수": {"전체 회사 수"},
    "등급별 수": {"등급별 수"},
    "가장 먼저 지원 top": {
        "가장 먼저 지원 top",
        "가장 먼저 지원 top 10",
        "가장 먼저 지원할 회사 top 우선순위",
    },
    "합격 시 입사 우선 고려 top": {
        "합격 시 입사 우선 고려 top",
        "합격 시 입사 우선 고려 top 10",
        "합격 시 입사 우선 고려 top 우선순위",
    },
    "전체 회사 초압축표": {"전체 회사 초압축표"},
    "등급별 그룹": {"등급별 그룹"},
    "기준별 best": {"기준별 best"},
    "조건 확인 시 순위가 크게 달라질 회사": {"조건 확인 시 순위가 크게 달라질 회사"},
    "특히 조심할 회사": {"특히 조심할 회사"},
    "실제 지원 순서": {"실제 지원 순서"},
}

ONE_PAGE_SUMMARY_ALIASES = {
    "가장 먼저 지원 top": {
        "가장 먼저 지원 top",
        "가장 먼저 지원 top 5~10",
        "가장 먼저 지원할 top 5~10",
    },
    "합격 시 입사 고려 top": {
        "합격 시 입사 고려 top",
        "합격 시 입사 고려 top 5",
    },
    "괜찮은 후보": {"괜찮은 후보"},
    "조건 확인 필요": {"조건 확인 필요"},
    "우선순위 낮음": {"우선순위 낮음"},
    "비추천": {"비추천"},
    "종합 1순위": {"종합 1순위"},
    "개발성장 1순위": {"개발성장 1순위"},
    "입사선택 1순위": {"입사선택 1순위"},
    "가장 큰 위험": {"가장 큰 위험"},
    "지금 가장 먼저 할 행동": {"지금 가장 먼저 할 행동"},
}


def _without_html_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def _control_metadata_region(text: str) -> str:
    m = re.search(r"^# 회사분석 마스터\s*$([\s\S]*?)(?=^#\s+|\Z)", text, re.M)
    return m.group(1) if m else ""


def _field_values(text: str, label: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(rf"^{re.escape(label)}:\s*(.*?)\s*$", text, re.M)]


def _field(text: str, label: str) -> str | None:
    values = _field_values(text, label)
    return values[0] if values else None


def _is_iso_date_or_datetime(value: str) -> bool:
    if not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?",
        value,
    ):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def _canonical_cid(n: int) -> str:
    return f"C{n:03d}"


def _company_like_heading_tokens(text: str) -> list[str]:
    visible = _without_html_comments(text)
    tokens: list[str] = []
    for line in visible.splitlines():
        m = re.match(r"^#\s+(C[^.\s]*)\.\s+.+?\s*$", line)
        if m:
            tokens.append(m.group(1))
    return tokens


def _raw_company_heading_records(text: str) -> list[tuple[str, str]]:
    visible = _without_html_comments(text)
    records: list[tuple[str, str]] = []
    for line in visible.splitlines():
        m = re.match(r"^#\s+(C\d+)\.\s+(.+?)\s*$", line)
        if m:
            records.append((m.group(1), m.group(2).strip()))
    return records


def _company_headings(text: str) -> list[str]:
    return [cid for cid, _ in _raw_company_heading_records(text)]


def _company_identity_map(text: str) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for cid, remainder in _raw_company_heading_records(text):
        company_name = remainder.split(" — ", 1)[0].strip()
        mapping[cid] = company_name
    return mapping


def _validate_cid_token(token: str, context: str, issues: list[str]) -> int | None:
    if not re.fullmatch(r"C\d+", token):
        issues.append(f"{context} malformed C-ID: {token!r}")
        return None
    n = int(token[1:])
    if n < 1:
        issues.append(f"{context} must not use C000 or non-positive company IDs")
        return None
    canonical = _canonical_cid(n)
    if token != canonical:
        issues.append(f"{context} malformed C-ID format: {token}; canonical form is {canonical}")
        return None
    return n


def _active_final_block(text: str, issues: list[str]) -> str | None:
    begin_count = text.count(ACTIVE_FINAL_BEGIN)
    end_count = text.count(ACTIVE_FINAL_END)
    if begin_count != 1 or end_count != 1:
        issues.append(
            "CURRENT Master must contain exactly one active final-result set "
            f"({ACTIVE_FINAL_BEGIN} ... {ACTIVE_FINAL_END}); got begin={begin_count}, end={end_count}"
        )
        return None
    begin = text.find(ACTIVE_FINAL_BEGIN)
    end = text.find(ACTIVE_FINAL_END)
    if end <= begin:
        issues.append("active final-result set markers are out of order")
        return None
    return text[begin + len(ACTIVE_FINAL_BEGIN):end]


def _section_body(text: str, heading: str) -> str | None:
    m = re.search(rf"^{re.escape(heading)}\s*$([\s\S]*?)(?=^#\s+|\Z)", text, re.M)
    return m.group(1) if m else None


def _top_level_heading_count(text: str, heading: str) -> int:
    return len(re.findall(rf"^{re.escape(heading)}\s*$", _without_html_comments(text), re.M))


def _content_lines(body: str) -> list[str]:
    visible = _without_html_comments(body)
    return [line.strip() for line in visible.splitlines() if line.strip()]


def _strip_structure_prefix(value: str) -> str:
    value = value.strip()
    value = re.sub(r"^(?:>\s*)+", "", value)
    value = re.sub(r"^(?:[-+*]\s+|\d+[.)]\s+)", "", value)
    value = re.sub(r"^[`_*~]+|[`_*~]+$", "", value)
    return value.strip()


def _normalized_value(value: str) -> str:
    value = _strip_structure_prefix(value)
    value = re.sub(r"[\s`_*~.:;!?]+$", "", value)
    return re.sub(r"\s+", " ", value).strip().lower()


def _is_placeholder_value(value: str) -> bool:
    normalized = _normalized_value(value)
    if not normalized:
        return True
    if normalized in PLACEHOLDER_ONLY_LINES:
        return True
    pieces = [piece.strip() for piece in re.split(r"[/|,;·]+", normalized) if piece.strip()]
    return bool(pieces) and all(piece in PLACEHOLDER_ONLY_LINES for piece in pieces)


def _is_placeholder_only(body: str) -> bool:
    lines = _content_lines(body)
    return not lines or all(_is_placeholder_value(line) for line in lines)


def _split_markdown_row(line: str) -> list[str]:
    inner = line[1:-1] if line.startswith("|") and line.endswith("|") else line
    cells: list[str] = []
    buf: list[str] = []
    escaped = False
    for ch in inner:
        if escaped:
            if ch == "|":
                buf.append("|")
            else:
                buf.append("\\")
                buf.append(ch)
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == "|":
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if escaped:
        buf.append("\\")
    cells.append("".join(buf).strip())
    return cells


def _markdown_table(body: str) -> tuple[list[str], list[list[str]]]:
    lines = _content_lines(body)
    for idx in range(len(lines) - 1):
        header = lines[idx]
        separator = lines[idx + 1]
        if not (header.startswith("|") and header.endswith("|")):
            continue
        if not (separator.startswith("|") and separator.endswith("|")):
            continue
        separator_cells = _split_markdown_row(separator)
        if not separator_cells or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in separator_cells):
            continue
        header_cells = _split_markdown_row(header)
        if len(separator_cells) != len(header_cells):
            continue
        rows: list[list[str]] = []
        for line in lines[idx + 2:]:
            if not (line.startswith("|") and line.endswith("|")):
                break
            rows.append(_split_markdown_row(line))
        return header_cells, rows
    return [], []


def _company_index_table(text: str) -> tuple[str | None, list[str], list[list[str]]]:
    visible = _without_html_comments(text)
    body = _section_body(visible, "# 전체 회사 인덱스")
    if body is None:
        return None, [], []
    headers, rows = _markdown_table(body)
    return body, headers, rows


def _rank_number(value: str) -> int | None:
    if _is_placeholder_value(value):
        return None
    normalized = _normalized_value(value)
    m = re.fullmatch(r"(?:공동\s*)?(\d+)(?:위)?", normalized)
    return int(m.group(1)) if m else None


def _company_ref_matches(value: str, cid: str, company_name: str) -> bool:
    normalized = _normalized_value(value)
    return normalized == cid.lower() or normalized == company_name.lower() or (
        cid.lower() in normalized and company_name.lower() in normalized
    )


def _company_matches_in_text(value: str, company_identity: dict[str, str]) -> list[str]:
    visible = _strip_structure_prefix(value)
    lower = visible.lower()
    matches: list[str] = []
    for cid, company_name in company_identity.items():
        if re.search(rf"\b{re.escape(cid)}\b", visible, re.I) or company_name.lower() in lower:
            matches.append(cid)
    return matches


def _company_mentions_in_order(value: str, company_identity: dict[str, str]) -> list[str]:
    visible = _strip_structure_prefix(value)
    lower = visible.lower()
    positioned: list[tuple[int, str]] = []
    for cid, company_name in company_identity.items():
        positions: list[int] = []
        m = re.search(rf"\b{re.escape(cid)}\b", visible, re.I)
        if m:
            positions.append(m.start())
        idx = lower.find(company_name.lower())
        if idx >= 0:
            positions.append(idx)
        if positions:
            positioned.append((min(positions), cid))
    positioned.sort(key=lambda x: (x[0], x[1]))
    return [cid for _, cid in positioned]


def _comparison_table_data(
    body: str, company_identity: dict[str, str]
) -> tuple[bool, list[str], list[str], dict[str, str]]:
    headers, rows = _markdown_table(body)
    if not headers or len(headers) != len(set(headers)):
        return False, [], [], {}
    if not set(FINAL_COMPARISON_REQUIRED_COLUMNS).issubset(set(headers)):
        return False, [], [], {}
    if len(rows) != len(company_identity):
        return False, [], [], {}

    col = {name: headers.index(name) for name in FINAL_COMPARISON_REQUIRED_COLUMNS}
    n = len(company_identity)
    expected_ranks = set(range(1, n + 1))
    application_ranks: list[int] = []
    offer_ranks: list[int] = []
    by_application_rank: dict[int, str] = {}
    by_offer_rank: dict[int, str] = {}
    grades: dict[str, str] = {}
    seen: set[str] = set()

    for row in rows:
        if len(row) != len(headers):
            return False, [], [], {}
        application_rank = _rank_number(row[col["지원순위"]])
        offer_rank = _rank_number(row[col["입사순위"]])
        if application_rank is None or offer_rank is None:
            return False, [], [], {}
        application_ranks.append(application_rank)
        offer_ranks.append(offer_rank)

        grade = row[col["최종등급"]].strip()
        if grade not in FINAL_GRADES:
            return False, [], [], {}

        matches = [
            cid for cid, name in company_identity.items()
            if _company_ref_matches(row[col["회사명"]], cid, name)
        ]
        if len(matches) != 1 or matches[0] in seen:
            return False, [], [], {}
        cid = matches[0]
        seen.add(cid)
        if application_rank in by_application_rank or offer_rank in by_offer_rank:
            return False, [], [], {}
        by_application_rank[application_rank] = cid
        by_offer_rank[offer_rank] = cid
        grades[cid] = grade

    if seen != set(company_identity):
        return False, [], [], {}
    if set(application_ranks) != expected_ranks or set(offer_ranks) != expected_ranks:
        return False, [], [], {}

    application_order = [by_application_rank[i] for i in range(1, n + 1)]
    offer_order = [by_offer_rank[i] for i in range(1, n + 1)]
    return True, application_order, offer_order, grades


def _comparison_table_is_built(body: str, company_identity: dict[str, str]) -> bool:
    return _comparison_table_data(body, company_identity)[0]


def _numbered_ranking_entries(body: str) -> list[tuple[int, str]]:
    entries: list[tuple[int, str]] = []
    for line in _content_lines(body):
        m = re.match(r"^(\d+)[.)]\s+(.+?)\s*$", line)
        if m:
            entries.append((int(m.group(1)), m.group(2).strip()))
    return entries


def _ranking_company_order(body: str, company_identity: dict[str, str]) -> list[str] | None:
    content_lines = _content_lines(body)
    entries = _numbered_ranking_entries(body)
    n = len(company_identity)
    if len(entries) != len(content_lines):
        return None
    if len(entries) != n:
        return None
    if [ordinal for ordinal, _ in entries] != list(range(1, n + 1)):
        return None

    order: list[str] = []
    seen: set[str] = set()
    for _, entry in entries:
        if _is_placeholder_value(entry):
            return None
        matches = _company_matches_in_text(entry, company_identity)
        if len(matches) != 1 or matches[0] in seen:
            return None
        cid = matches[0]
        seen.add(cid)
        order.append(cid)
    if seen != set(company_identity):
        return None
    return order


def _ranking_is_built(body: str, company_identity: dict[str, str]) -> bool:
    return _ranking_company_order(body, company_identity) is not None


def _grade_reflection_map(body: str, company_ids: list[str]) -> dict[str, str] | None:
    result: dict[str, str] = {}
    lines = _content_lines(body)
    for cid in company_ids:
        matching_lines = [line for line in lines if re.search(rf"\b{re.escape(cid)}\b", line)]
        if len(matching_lines) != 1:
            return None
        matched_grades = [grade for grade in FINAL_GRADES if grade in matching_lines[0]]
        if len(matched_grades) != 1:
            return None
        result[cid] = matched_grades[0]
    return result


def _grade_reflection_is_built(body: str, company_ids: list[str]) -> bool:
    return _grade_reflection_map(body, company_ids) is not None


def _canonical_summary_label(label: str, aliases: dict[str, set[str]]) -> str | None:
    normalized = _normalized_value(label)
    for canonical, accepted in aliases.items():
        if normalized in accepted:
            return canonical
    return None


def _summary_values(body: str, aliases: dict[str, set[str]]) -> dict[str, list[str]]:
    values: dict[str, list[str]] = {}
    for line in _content_lines(body):
        content = _strip_structure_prefix(line)
        if ":" not in content:
            continue
        label, value = content.split(":", 1)
        canonical = _canonical_summary_label(label, aliases)
        if canonical is not None:
            values.setdefault(canonical, []).append(value.strip())
    return values


def _value_mentions_current_company(value: str, company_identity: dict[str, str]) -> bool:
    return bool(_company_mentions_in_order(value, company_identity))


def _company_count_value_is_built(value: str, company_count: int) -> bool:
    normalized = _normalized_value(value)
    m = re.fullmatch(r"(?:총\s*)?(\d+)\s*(?:개(?:사)?|곳)?", normalized)
    return bool(m) and int(m.group(1)) == company_count


def _final_grade_counts_from_map(grade_map: dict[str, str] | None) -> dict[str, int] | None:
    if grade_map is None:
        return None
    counts = {grade: 0 for grade in FINAL_GRADES}
    for grade in grade_map.values():
        counts[grade] += 1
    return counts


def _final_grade_counts(body: str, company_ids: list[str]) -> dict[str, int] | None:
    return _final_grade_counts_from_map(_grade_reflection_map(body, company_ids))


def _grade_count_value_is_built(value: str, expected_counts: dict[str, int]) -> bool:
    normalized = _normalized_value(value)
    declared: dict[str, int] = {}
    for grade in FINAL_GRADES:
        matches = re.findall(rf"{re.escape(grade.lower())}\s*[:=]?\s*(\d+)\s*(?:개(?:사)?|곳)?", normalized)
        if len(matches) > 1:
            return False
        if matches:
            declared[grade] = int(matches[0])

    if not declared:
        return False
    if any(count != expected_counts[grade] for grade, count in declared.items()):
        return False

    expected_nonzero = {grade: count for grade, count in expected_counts.items() if count > 0}
    declared_nonzero = {grade: count for grade, count in declared.items() if count > 0}
    return declared_nonzero == expected_nonzero


def _summary_has_exact_required_values(
    values: dict[str, list[str]], required_keys: set[str]
) -> bool:
    if set(values) != required_keys:
        return False
    return all(len(values[key]) == 1 and not _is_placeholder_value(values[key][0]) for key in required_keys)


def _is_explicit_none_value(value: str) -> bool:
    normalized = _normalized_value(value)
    return bool(
        re.fullmatch(
            r"(?:(?:해당|대상)\s*(?:회사\s*)?)?없음(?:\s*\(?\s*0\s*(?:개(?:사)?|곳)?\s*\)?)?",
            normalized,
        )
    )


def _company_or_none_value_is_built(value: str, company_identity: dict[str, str]) -> bool:
    if _is_explicit_none_value(value):
        return True
    return bool(_company_mentions_in_order(value, company_identity))


def _all_current_companies_are_mentioned(value: str, company_identity: dict[str, str]) -> bool:
    return set(_company_mentions_in_order(value, company_identity)) == set(company_identity)


def _all_current_grades_are_mentioned(value: str, grade_map: dict[str, str] | None) -> bool:
    if grade_map is None:
        return False
    required_grades = set(grade_map.values())
    return all(grade in value for grade in required_grades)


def _ordered_company_value_matches(
    value: str, expected_order: list[str] | None, company_identity: dict[str, str]
) -> bool:
    mentions = _company_mentions_in_order(value, company_identity)
    if expected_order is None:
        return set(mentions) == set(company_identity)
    return mentions == expected_order


def _single_company_value_is_built(value: str, company_identity: dict[str, str]) -> bool:
    return len(_company_mentions_in_order(value, company_identity)) == 1


def _grade_group_value_is_built(
    value: str,
    grade: str,
    company_identity: dict[str, str],
    grade_map: dict[str, str] | None,
) -> bool:
    if grade_map is None:
        return False
    expected = {cid for cid, current_grade in grade_map.items() if current_grade == grade}
    if not expected:
        return _is_explicit_none_value(value)
    return set(_company_mentions_in_order(value, company_identity)) == expected


def _semantic_anchor_value_is_built(value: str, anchors: set[str]) -> bool:
    if _is_explicit_none_value(value):
        return True
    normalized = _normalized_value(value)
    return any(anchor.lower() in normalized for anchor in anchors)


def _practical_summary_is_built(
    body: str,
    company_identity: dict[str, str],
    expected_grade_counts: dict[str, int] | None,
    grade_map: dict[str, str] | None = None,
    application_order: list[str] | None = None,
    offer_order: list[str] | None = None,
) -> bool:
    if _is_placeholder_only(body):
        return False
    values = _summary_values(body, PRACTICAL_SUMMARY_ALIASES)
    required = set(PRACTICAL_SUMMARY_ALIASES)
    if not _summary_has_exact_required_values(values, required):
        return False

    company_count = values["전체 회사 수"][0]
    grade_counts = values["등급별 수"][0]
    application_top = values["가장 먼저 지원 top"][0]
    offer_top = values["합격 시 입사 우선 고려 top"][0]
    if not _company_count_value_is_built(company_count, len(company_identity)):
        return False
    if expected_grade_counts is None or not _grade_count_value_is_built(grade_counts, expected_grade_counts):
        return False
    if not _value_mentions_current_company(application_top, company_identity):
        return False
    if not _value_mentions_current_company(offer_top, company_identity):
        return False

    if not (
        _all_current_companies_are_mentioned(values["전체 회사 초압축표"][0], company_identity)
        and _all_current_grades_are_mentioned(values["전체 회사 초압축표"][0], grade_map)
    ):
        return False
    if not (
        _all_current_companies_are_mentioned(values["등급별 그룹"][0], company_identity)
        and _all_current_grades_are_mentioned(values["등급별 그룹"][0], grade_map)
    ):
        return False
    for label in ("기준별 best", "조건 확인 시 순위가 크게 달라질 회사", "특히 조심할 회사"):
        if not _company_or_none_value_is_built(values[label][0], company_identity):
            return False
    if not _ordered_company_value_matches(values["실제 지원 순서"][0], application_order, company_identity):
        return False

    if application_order:
        mentions = _company_mentions_in_order(application_top, company_identity)
        if not mentions or mentions[0] != application_order[0]:
            return False
    if offer_order:
        mentions = _company_mentions_in_order(offer_top, company_identity)
        if not mentions or mentions[0] != offer_order[0]:
            return False
    return True


def _one_page_summary_is_built(
    body: str,
    company_identity: dict[str, str],
    grade_map: dict[str, str] | None = None,
    application_order: list[str] | None = None,
    offer_order: list[str] | None = None,
) -> bool:
    if _is_placeholder_only(body):
        return False
    values = _summary_values(body, ONE_PAGE_SUMMARY_ALIASES)
    required = set(ONE_PAGE_SUMMARY_ALIASES)
    if not _summary_has_exact_required_values(values, required):
        return False

    required_company_anchors = (
        "가장 먼저 지원 top",
        "합격 시 입사 고려 top",
        "종합 1순위",
        "개발성장 1순위",
        "입사선택 1순위",
    )
    for label in required_company_anchors:
        if not _value_mentions_current_company(values[label][0], company_identity):
            return False

    for label in ("종합 1순위", "개발성장 1순위", "입사선택 1순위"):
        if not _single_company_value_is_built(values[label][0], company_identity):
            return False
    for label in ("괜찮은 후보", "조건 확인 필요"):
        if not _company_or_none_value_is_built(values[label][0], company_identity):
            return False
    if not _grade_group_value_is_built(values["우선순위 낮음"][0], "우선순위 낮음", company_identity, grade_map):
        return False
    if not _grade_group_value_is_built(values["비추천"][0], "비추천", company_identity, grade_map):
        return False
    if not _semantic_anchor_value_is_built(values["가장 큰 위험"][0], RISK_SEMANTIC_ANCHORS):
        return False
    if not _semantic_anchor_value_is_built(values["지금 가장 먼저 할 행동"][0], ACTION_SEMANTIC_ANCHORS):
        return False

    if application_order:
        mentions = _company_mentions_in_order(values["가장 먼저 지원 top"][0], company_identity)
        if not mentions or mentions[0] != application_order[0]:
            return False
    if offer_order:
        mentions = _company_mentions_in_order(values["합격 시 입사 고려 top"][0], company_identity)
        if not mentions or mentions[0] != offer_order[0]:
            return False
        offer_choice = _company_mentions_in_order(values["입사선택 1순위"][0], company_identity)
        if not offer_choice or offer_choice[0] != offer_order[0]:
            return False
    return True


def _validate_final_summary_order(block: str, issues: list[str]) -> None:
    practical = re.search(r"^# 최종 실전 요약본\s*$", block, re.M)
    one_page = re.search(r"^# 마지막 1페이지 초압축본\s*$", block, re.M)
    if practical is not None and one_page is not None and practical.start() > one_page.start():
        issues.append("CURRENT final summary order must place # 최종 실전 요약본 before # 마지막 1페이지 초압축본")
    top_headings = re.findall(r"^#\s+.+$", block, re.M)
    if top_headings and top_headings[-1].strip() != "# 마지막 1페이지 초압축본":
        issues.append("CURRENT # 마지막 1페이지 초압축본 must be the last top-level heading in the active final-result set")


def _validate_document_final_terminality(text: str, issues: list[str]) -> None:
    end = text.find(ACTIVE_FINAL_END)
    if end < 0:
        return
    tail = _without_html_comments(text[end + len(ACTIVE_FINAL_END):])
    if re.search(r"^#\s+.+$", tail, re.M):
        issues.append(
            "CURRENT # 마지막 1페이지 초압축본 must remain the document-level final top-level section; "
            "no active top-level heading may follow the active final-result set"
        )


def _validate_v1_text(text: str) -> list[str]:
    issues: list[str] = []
    visible = _without_html_comments(text)
    control = _control_metadata_region(visible)

    for label in REQUIRED_METADATA_LABELS:
        count = len(_field_values(control, label))
        if count != 1:
            issues.append(f"required metadata {label} must appear exactly once in the control block; got {count}")

    for label, expected in {"Master Schema": "CA-MASTER-1", "Analysis Standard Version": "CA-STANDARD-1"}.items():
        actual = _field(control, label)
        if actual != expected:
            issues.append(f"{label} must be {expected}; got {actual!r}")

    revision = _field(control, "Master Revision")
    if revision is None or not revision.isdigit() or int(revision) < 1:
        issues.append("Master Revision must be a positive integer")

    state = _field(control, "문서 상태")
    if state not in DOMAIN_STATES:
        issues.append(f"invalid 문서 상태: {state!r}")

    final_state = _field(control, "전체 최종비교 상태")
    if final_state not in FINAL_STATES:
        issues.append(f"invalid 전체 최종비교 상태: {final_state!r}")

    if state in DOMAIN_STATES and final_state in FINAL_STATES and (state, final_state) not in ALLOWED_PERSISTED_STATE_PAIRS:
        issues.append(
            "persisted document/final state pairing is invalid; allowed pairs are "
            "ACCUMULATING/NOT_BUILT, CURRENT/CURRENT, STALE_AFTER_NEW_COMPANY/STALE_AFTER_NEW_COMPANY"
        )

    raw_company_like = _company_like_heading_tokens(text)
    for token in raw_company_like:
        _validate_cid_token(token, "company heading", issues)

    headings = _company_headings(text)

    last_updated = _field(control, "마지막 업데이트")
    template_last_updated = last_updated == "YYYY-MM-DD" and not headings
    if last_updated is None or not (template_last_updated or _is_iso_date_or_datetime(last_updated)):
        issues.append("마지막 업데이트 must be an ISO date/datetime; empty template may use YYYY-MM-DD")

    final_updated = _field(control, "전체 최종비교 마지막 갱신 시점")
    if final_state == "NOT_BUILT":
        if final_updated != "NONE":
            issues.append("전체 최종비교 마지막 갱신 시점 must be NONE when 전체 최종비교 상태 is NOT_BUILT")
    elif final_state in {"CURRENT", "STALE_AFTER_NEW_COMPANY"}:
        if final_updated is None or not _is_iso_date_or_datetime(final_updated):
            issues.append(
                "전체 최종비교 마지막 갱신 시점 must be an ISO date/datetime when final comparison is CURRENT or STALE_AFTER_NEW_COMPANY"
            )

    last_id = _field(control, "마지막 회사 ID")
    next_id = _field(control, "다음 회사 ID")

    if len(headings) != len(set(headings)):
        issues.append("duplicate company ID heading detected")

    for cid in headings:
        _validate_cid_token(cid, "company heading", issues)

    index_body, index_headers, index_rows = _company_index_table(text)
    index_ids: list[str] = []
    if index_body is None:
        issues.append("company index section # 전체 회사 인덱스 is required")
    elif not index_headers:
        issues.append("company index must contain a valid Markdown table")
    else:
        if len(index_headers) != len(set(index_headers)):
            issues.append("company index must not contain duplicate columns")
        missing_index_columns = [col for col in INDEX_REQUIRED_COLUMNS if index_headers.count(col) != 1]
        if missing_index_columns:
            issues.append(f"company index missing required column(s): {missing_index_columns}")
        malformed_rows = [row for row in index_rows if len(row) != len(index_headers)]
        if malformed_rows:
            issues.append("company index contains malformed row width")
        if "ID" in index_headers:
            id_col = index_headers.index("ID")
            for row in index_rows:
                if len(row) <= id_col:
                    continue
                token = row[id_col].strip()
                index_ids.append(token)
                _validate_cid_token(token, "company index", issues)

    if len(index_ids) != len(set(index_ids)):
        issues.append("duplicate company ID in company index detected")

    if headings:
        expected_ids = [_canonical_cid(n) for n in range(1, len(headings) + 1)]
        if headings != expected_ids:
            issues.append(f"company ID sequence must be contiguous from C001 with no gap/loss; got {headings}")
        expected_last = expected_ids[-1]
        expected_next = _canonical_cid(len(headings) + 1)
        if last_id != expected_last:
            issues.append(f"마지막 회사 ID must be {expected_last}")
        if next_id != expected_next:
            issues.append(f"다음 회사 ID must be {expected_next}")
        if index_ids != headings:
            issues.append(f"company index IDs must exactly match company detail sequence; index={index_ids}, details={headings}")
        if index_body is not None and index_headers and len(index_rows) != len(headings):
            issues.append("company index row count must exactly match the current company count")
    else:
        if last_id != "NONE":
            issues.append("empty Master 마지막 회사 ID must be NONE")
        if next_id != "C001":
            issues.append("empty Master 다음 회사 ID must be C001")
        if index_ids:
            issues.append("empty Master company index must not contain company IDs")
        if index_body is not None and index_headers and index_rows:
            issues.append("empty Master company index must not contain company rows")

    count = _field(control, "현재 분석 완료 회사 수")
    if count is None or not count.isdigit():
        issues.append("현재 분석 완료 회사 수 must be an integer")
    elif int(count) != len(headings):
        issues.append("현재 분석 완료 회사 수 does not match company headings")

    is_current = (state, final_state) == ("CURRENT", "CURRENT")
    if is_current:
        block = _active_final_block(text, issues)
        if block is not None:
            for heading in FINAL_REQUIRED_HEADINGS:
                heading_count = _top_level_heading_count(block, heading)
                if heading_count != 1:
                    issues.append(
                        f"CURRENT active final-result set requires {heading} exactly once; got {heading_count}"
                    )
            _validate_final_summary_order(block, issues)
            _validate_document_final_terminality(text, issues)

            company_identity = _company_identity_map(text)
            comparison_body = _section_body(block, "# 전체 최종 비교")
            comparison_ok = False
            comparison_application_order: list[str] = []
            comparison_offer_order: list[str] = []
            comparison_grades: dict[str, str] = {}
            if comparison_body is not None:
                comparison_ok, comparison_application_order, comparison_offer_order, comparison_grades = _comparison_table_data(
                    comparison_body, company_identity
                )
                if not comparison_ok:
                    issues.append(
                        "CURRENT # 전체 최종 비교 must contain all 17 required columns, exactly one row per current company, "
                        "valid final grades, and exact 1..N 지원순위/입사순위 permutations"
                    )

            ranking_orders: dict[str, list[str] | None] = {}
            for ranking_heading in ("# 지원 우선순위", "# 합격했을 때 입사 우선순위"):
                ranking_body = _section_body(block, ranking_heading)
                order = _ranking_company_order(ranking_body, company_identity) if ranking_body is not None else None
                ranking_orders[ranking_heading] = order
                if ranking_body is not None and order is None:
                    issues.append(
                        f"CURRENT {ranking_heading} must contain exactly one 1..N numbered entry for every current company "
                        "with no missing, duplicate, extra, placeholder, or arbitrary-token entry"
                    )

            application_order = ranking_orders.get("# 지원 우선순위")
            offer_order = ranking_orders.get("# 합격했을 때 입사 우선순위")
            if comparison_ok and application_order is not None and comparison_application_order != application_order:
                issues.append("CURRENT # 전체 최종 비교 지원순위 must agree with # 지원 우선순위")
            if comparison_ok and offer_order is not None and comparison_offer_order != offer_order:
                issues.append("CURRENT # 전체 최종 비교 입사순위 must agree with # 합격했을 때 입사 우선순위")

            grade_body = _section_body(block, "# 최종등급 및 회사 전체 반영 상태")
            grade_map: dict[str, str] | None = None
            if grade_body is None:
                issues.append("CURRENT active final-result set missing company-wide final-grade reflection section")
            else:
                for cid in headings:
                    if len(re.findall(rf"\b{re.escape(cid)}\b", grade_body)) != 1:
                        issues.append(f"CURRENT final-grade reflection must contain {cid} exactly once")
                grade_map = _grade_reflection_map(grade_body, headings)
                if grade_map is None:
                    issues.append(
                        "CURRENT # 최종등급 및 회사 전체 반영 상태 must bind every current C-ID "
                        "to exactly one valid final grade, not placeholder/arbitrary-token content"
                    )

            if comparison_ok and grade_map is not None and comparison_grades != grade_map:
                issues.append("CURRENT final grade in # 전체 최종 비교 must agree with # 최종등급 및 회사 전체 반영 상태")

            final_grade_counts = _final_grade_counts_from_map(grade_map)
            practical_body = _section_body(block, "# 최종 실전 요약본")
            if practical_body is not None and not _practical_summary_is_built(
                practical_body,
                company_identity,
                final_grade_counts,
                grade_map,
                application_order,
                offer_order,
            ):
                issues.append(
                    "CURRENT # 최종 실전 요약본 must contain each of the 10 required Golden items exactly once, "
                    "with correct company/grade counts and application/offer TOP anchors consistent with current rankings"
                )

            one_page_body = _section_body(block, "# 마지막 1페이지 초압축본")
            if one_page_body is not None and not _one_page_summary_is_built(
                one_page_body,
                company_identity,
                grade_map,
                application_order,
                offer_order,
            ):
                issues.append(
                    "CURRENT # 마지막 1페이지 초압축본 must contain each of the 11 required Golden items exactly once, "
                    "with current-company-linked anchors and application/offer TOP consistency"
                )
    else:
        if ACTIVE_FINAL_BEGIN in text or ACTIVE_FINAL_END in text:
            issues.append("non-CURRENT Master must not claim an active final-result set")

    return issues



MASTER_SCHEMA_V1 = "CA-MASTER-1"
MASTER_SCHEMA_V2 = "CA-MASTER-2"
REVIEWED_BASELINE_HEADING = "# REVIEWED BASELINE"
ACTIVE_INDEX_HEADING = "# ACTIVE 회사 인덱스"
ACTIVE_DETAIL_HEADING = "# ACTIVE 회사별 상세분석"
V2_REQUIRED_METADATA_LABELS = (
    "Master Schema",
    "Analysis Standard Version",
    "Master Revision",
    "문서 상태",
    "마지막 업데이트",
    "전체 등록 회사 수",
    "ACTIVE 회사 수",
    "REVIEWED 회사 수",
    "마지막 발급 회사 ID",
    "다음 회사 ID",
    "전체 최종비교 상태",
    "전체 최종비교 마지막 갱신 시점",
)
REVIEWED_REQUIRED_COLUMNS = (
    "C-ID",
    "회사명",
    "회사 식별 단서",
    "Reviewed Posting",
    "Posting URL",
    "Posting Fingerprint",
    "검토일",
    "당시 최종판단",
    "Posting Review State",
)


def _master_schema(text: str) -> str | None:
    return _field(_control_metadata_region(_without_html_comments(text)), "Master Schema")


def _table_for_section(text: str, heading: str) -> tuple[str | None, list[str], list[list[str]]]:
    visible = _without_html_comments(text)
    body = _section_body(visible, heading)
    if body is None:
        return None, [], []
    headers, rows = _markdown_table(body)
    return body, headers, rows


def _rows_as_dicts(headers: list[str], rows: list[list[str]]) -> list[dict[str, str]]:
    return [dict(zip(headers, row)) for row in rows if len(row) == len(headers)]


def _reviewed_baseline_rows(text: str) -> list[dict[str, str]]:
    _body, headers, rows = _table_for_section(text, REVIEWED_BASELINE_HEADING)
    return _rows_as_dicts(headers, rows)


def _active_index_rows(text: str) -> list[dict[str, str]]:
    _body, headers, rows = _table_for_section(text, ACTIVE_INDEX_HEADING)
    return _rows_as_dicts(headers, rows)


def _active_company_identity_map(text: str) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for row in _active_index_rows(text):
        cid = row.get("ID", "").strip()
        name = row.get("회사명", "").strip()
        if cid and name:
            mapping[cid] = name
    return mapping


def _stable_company_identity_map(text: str) -> dict[str, str]:
    if _master_schema(text) == MASTER_SCHEMA_V1:
        return _company_identity_map(text)
    mapping: dict[str, str] = {}
    for row in _reviewed_baseline_rows(text):
        cid = row.get("C-ID", "").strip()
        name = row.get("회사명", "").strip()
        if cid and name and cid not in mapping:
            mapping[cid] = name
    for cid, name in _active_company_identity_map(text).items():
        mapping.setdefault(cid, name)
    return mapping


def _allocated_company_ids(text: str) -> list[str]:
    return sorted(_stable_company_identity_map(text), key=lambda x: int(x[1:]))


def _v2_validate_current_final(text: str, company_identity: dict[str, str], company_ids: list[str], issues: list[str]) -> None:
    block = _active_final_block(text, issues)
    if block is None:
        return
    for heading in FINAL_REQUIRED_HEADINGS:
        heading_count = _top_level_heading_count(block, heading)
        if heading_count != 1:
            issues.append(f"CURRENT active final-result set requires {heading} exactly once; got {heading_count}")
    _validate_final_summary_order(block, issues)
    _validate_document_final_terminality(text, issues)

    comparison_body = _section_body(block, "# 전체 최종 비교")
    comparison_ok = False
    comparison_application_order: list[str] = []
    comparison_offer_order: list[str] = []
    comparison_grades: dict[str, str] = {}
    if comparison_body is not None:
        comparison_ok, comparison_application_order, comparison_offer_order, comparison_grades = _comparison_table_data(
            comparison_body, company_identity
        )
        if not comparison_ok:
            issues.append(
                "CURRENT # 전체 최종 비교 must contain all 17 required columns, exactly one row per ACTIVE company, "
                "valid final grades, and exact 1..N 지원순위/입사순위 permutations"
            )

    ranking_orders: dict[str, list[str] | None] = {}
    for ranking_heading in ("# 지원 우선순위", "# 합격했을 때 입사 우선순위"):
        ranking_body = _section_body(block, ranking_heading)
        order = _ranking_company_order(ranking_body, company_identity) if ranking_body is not None else None
        ranking_orders[ranking_heading] = order
        if ranking_body is not None and order is None:
            issues.append(
                f"CURRENT {ranking_heading} must contain exactly one 1..N numbered entry for every ACTIVE company"
            )

    application_order = ranking_orders.get("# 지원 우선순위")
    offer_order = ranking_orders.get("# 합격했을 때 입사 우선순위")
    if comparison_ok and application_order is not None and comparison_application_order != application_order:
        issues.append("CURRENT # 전체 최종 비교 지원순위 must agree with # 지원 우선순위")
    if comparison_ok and offer_order is not None and comparison_offer_order != offer_order:
        issues.append("CURRENT # 전체 최종 비교 입사순위 must agree with # 합격했을 때 입사 우선순위")

    grade_body = _section_body(block, "# 최종등급 및 회사 전체 반영 상태")
    grade_map: dict[str, str] | None = None
    if grade_body is None:
        issues.append("CURRENT active final-result set missing company-wide final-grade reflection section")
    else:
        for cid in company_ids:
            if len(re.findall(rf"\b{re.escape(cid)}\b", grade_body)) != 1:
                issues.append(f"CURRENT final-grade reflection must contain {cid} exactly once")
        grade_map = _grade_reflection_map(grade_body, company_ids)
        if grade_map is None:
            issues.append("CURRENT final-grade reflection must bind every ACTIVE C-ID to one valid final grade")

    if comparison_ok and grade_map is not None and comparison_grades != grade_map:
        issues.append("CURRENT final grade in # 전체 최종 비교 must agree with # 최종등급 및 회사 전체 반영 상태")

    final_grade_counts = _final_grade_counts_from_map(grade_map)
    practical_body = _section_body(block, "# 최종 실전 요약본")
    if practical_body is not None and not _practical_summary_is_built(
        practical_body, company_identity, final_grade_counts, grade_map, application_order, offer_order
    ):
        issues.append("CURRENT # 최종 실전 요약본 must be built from ACTIVE companies only and satisfy Golden summary anchors")
    one_page_body = _section_body(block, "# 마지막 1페이지 초압축본")
    if one_page_body is not None and not _one_page_summary_is_built(
        one_page_body, company_identity, grade_map, application_order, offer_order
    ):
        issues.append("CURRENT # 마지막 1페이지 초압축본 must be built from ACTIVE companies only and satisfy Golden summary anchors")


def _validate_v2_text(text: str) -> list[str]:
    issues: list[str] = []
    visible = _without_html_comments(text)
    control = _control_metadata_region(visible)

    for label in V2_REQUIRED_METADATA_LABELS:
        count = len(_field_values(control, label))
        if count != 1:
            issues.append(f"required metadata {label} must appear exactly once in the control block; got {count}")

    if _field(control, "Master Schema") != MASTER_SCHEMA_V2:
        issues.append(f"Master Schema must be {MASTER_SCHEMA_V2}; got {_field(control, 'Master Schema')!r}")
    if _field(control, "Analysis Standard Version") != "CA-STANDARD-1":
        issues.append("Analysis Standard Version must be CA-STANDARD-1")

    revision = _field(control, "Master Revision")
    if revision is None or not revision.isdigit() or int(revision) < 1:
        issues.append("Master Revision must be a positive integer")

    state = _field(control, "문서 상태")
    final_state = _field(control, "전체 최종비교 상태")
    if state not in DOMAIN_STATES:
        issues.append(f"invalid 문서 상태: {state!r}")
    if final_state not in FINAL_STATES:
        issues.append(f"invalid 전체 최종비교 상태: {final_state!r}")
    if state in DOMAIN_STATES and final_state in FINAL_STATES and (state, final_state) not in ALLOWED_PERSISTED_STATE_PAIRS:
        issues.append("persisted document/final state pairing is invalid")

    reviewed_body, reviewed_headers, reviewed_table_rows = _table_for_section(text, REVIEWED_BASELINE_HEADING)
    if reviewed_body is None:
        issues.append(f"{REVIEWED_BASELINE_HEADING} is required")
    elif not reviewed_headers:
        issues.append("REVIEWED BASELINE must contain a valid Markdown table")
    else:
        missing = [c for c in REVIEWED_REQUIRED_COLUMNS if reviewed_headers.count(c) != 1]
        if missing:
            issues.append(f"REVIEWED BASELINE missing required column(s): {missing}")
        if len(reviewed_headers) != len(set(reviewed_headers)):
            issues.append("REVIEWED BASELINE must not contain duplicate columns")
        if any(len(r) != len(reviewed_headers) for r in reviewed_table_rows):
            issues.append("REVIEWED BASELINE contains malformed row width")

    active_body, active_headers, active_table_rows = _table_for_section(text, ACTIVE_INDEX_HEADING)
    if active_body is None:
        issues.append(f"{ACTIVE_INDEX_HEADING} is required")
    elif not active_headers:
        issues.append("ACTIVE company index must contain a valid Markdown table")
    else:
        missing = [c for c in INDEX_REQUIRED_COLUMNS if active_headers.count(c) != 1]
        if missing:
            issues.append(f"ACTIVE company index missing required column(s): {missing}")
        if len(active_headers) != len(set(active_headers)):
            issues.append("ACTIVE company index must not contain duplicate columns")
        if any(len(r) != len(active_headers) for r in active_table_rows):
            issues.append("ACTIVE company index contains malformed row width")

    if _section_body(visible, ACTIVE_DETAIL_HEADING) is None:
        if not re.search(rf"^{re.escape(ACTIVE_DETAIL_HEADING)}\s*$", visible, re.M):
            issues.append(f"{ACTIVE_DETAIL_HEADING} is required")

    reviewed_rows = _rows_as_dicts(reviewed_headers, reviewed_table_rows)
    active_rows = _rows_as_dicts(active_headers, active_table_rows)
    active_ids: list[str] = []
    active_names: dict[str, str] = {}
    for row in active_rows:
        cid = row.get("ID", "").strip()
        name = row.get("회사명", "").strip()
        active_ids.append(cid)
        _validate_cid_token(cid, "ACTIVE company index", issues)
        if cid in active_names:
            issues.append(f"duplicate ACTIVE company ID detected: {cid}")
        else:
            active_names[cid] = name
    if len(active_ids) != len(set(active_ids)):
        issues.append("duplicate ACTIVE company ID in ACTIVE company index detected")

    detail_records = _raw_company_heading_records(text)
    detail_ids = [cid for cid, _ in detail_records]
    if len(detail_ids) != len(set(detail_ids)):
        issues.append("duplicate ACTIVE company detail heading detected")
    for cid in detail_ids:
        _validate_cid_token(cid, "ACTIVE company heading", issues)
    if detail_ids != active_ids:
        issues.append(f"ACTIVE company index IDs must exactly match ACTIVE detail sequence; index={active_ids}, details={detail_ids}")
    for cid, remainder in detail_records:
        heading_name = remainder.split(" — ", 1)[0].strip()
        if active_names.get(cid) != heading_name:
            issues.append(f"ACTIVE company identity mismatch for {cid}: index={active_names.get(cid)!r}, detail={heading_name!r}")

    reviewed_identity: dict[str, str] = {}
    reviewed_state_ids: set[str] = set()
    seen_posting_keys: set[tuple[str, str]] = set()
    for row in reviewed_rows:
        cid = row.get("C-ID", "").strip()
        name = row.get("회사명", "").strip()
        cue = row.get("회사 식별 단서", "").strip()
        title = row.get("Reviewed Posting", "").strip()
        url = row.get("Posting URL", "").strip()
        fingerprint = row.get("Posting Fingerprint", "").strip()
        reviewed_date = row.get("검토일", "").strip()
        judgment = row.get("당시 최종판단", "").strip()
        review_state = row.get("Posting Review State", "").strip()
        _validate_cid_token(cid, "REVIEWED BASELINE", issues)
        if not name:
            issues.append(f"REVIEWED BASELINE {cid} company name is required")
        if not cue:
            issues.append(f"REVIEWED BASELINE {cid} company identity cue is required")
        if not title:
            issues.append(f"REVIEWED BASELINE {cid} Reviewed Posting title is required")
        if not url:
            issues.append(f"REVIEWED BASELINE {cid} Posting URL or explicit NONE is required")
        if not fingerprint:
            issues.append(f"REVIEWED BASELINE {cid} Posting Fingerprint is required")
        if not reviewed_date or not _is_iso_date_or_datetime(reviewed_date):
            issues.append(f"REVIEWED BASELINE {cid} 검토일 must be an ISO date/datetime")
        if not judgment:
            issues.append(f"REVIEWED BASELINE {cid} prior judgment is required")
        if review_state not in {"REVIEWED", "CLOSED_OR_UNAVAILABLE"}:
            issues.append(f"REVIEWED BASELINE {cid} Posting Review State must be REVIEWED or CLOSED_OR_UNAVAILABLE")
        if cid in reviewed_identity and reviewed_identity[cid] != name:
            issues.append(f"REVIEWED BASELINE stable identity mismatch for {cid}")
        reviewed_identity.setdefault(cid, name)
        if review_state == "REVIEWED":
            reviewed_state_ids.add(cid)
        key = (cid, fingerprint)
        if fingerprint and key in seen_posting_keys:
            issues.append(f"duplicate REVIEWED posting fingerprint for {cid}: {fingerprint}")
        seen_posting_keys.add(key)

    for cid, name in active_names.items():
        if cid in reviewed_identity and reviewed_identity[cid] != name:
            issues.append(f"stable company identity mismatch for {cid}: REVIEWED={reviewed_identity[cid]!r}, ACTIVE={name!r}")

    registered_ids = set(reviewed_identity) | set(active_names)
    active_id_set = set(active_names)
    reviewed_only_ids = reviewed_state_ids - active_id_set

    def _count_field(label: str, expected: int) -> None:
        value = _field(control, label)
        if value is None or not value.isdigit():
            issues.append(f"{label} must be an integer")
        elif int(value) != expected:
            issues.append(f"{label} does not match canonical registry; expected {expected}, got {value}")

    _count_field("전체 등록 회사 수", len(registered_ids))
    _count_field("ACTIVE 회사 수", len(active_id_set))
    _count_field("REVIEWED 회사 수", len(reviewed_only_ids))

    last_updated = _field(control, "마지막 업데이트")
    template_last_updated = last_updated == "YYYY-MM-DD" and not registered_ids
    if last_updated is None or not (template_last_updated or _is_iso_date_or_datetime(last_updated)):
        issues.append("마지막 업데이트 must be an ISO date/datetime; empty template may use YYYY-MM-DD")

    final_updated = _field(control, "전체 최종비교 마지막 갱신 시점")
    if final_state == "NOT_BUILT":
        if final_updated != "NONE":
            issues.append("전체 최종비교 마지막 갱신 시점 must be NONE when 전체 최종비교 상태 is NOT_BUILT")
    elif final_state in {"CURRENT", "STALE_AFTER_NEW_COMPANY"}:
        if final_updated is None or not _is_iso_date_or_datetime(final_updated):
            issues.append("전체 최종비교 마지막 갱신 시점 must be ISO when final comparison is CURRENT or STALE")

    last_issued = _field(control, "마지막 발급 회사 ID")
    next_id = _field(control, "다음 회사 ID")
    observed_numeric = [int(cid[1:]) for cid in registered_ids if re.fullmatch(r"C\d+", cid)]
    if registered_ids:
        last_num = _validate_cid_token(last_issued or "", "마지막 발급 회사 ID", issues)
        if last_num is not None:
            if observed_numeric and last_num < max(observed_numeric):
                issues.append("마지막 발급 회사 ID must be >= every retained stable C-ID")
            expected_next = _canonical_cid(last_num + 1)
            if next_id != expected_next:
                issues.append(f"다음 회사 ID must be {expected_next}")
        else:
            if next_id is None:
                issues.append("다음 회사 ID is required")
    else:
        if last_issued != "NONE":
            issues.append("empty CA-MASTER-2 마지막 발급 회사 ID must be NONE")
        if next_id != "C001":
            issues.append("empty CA-MASTER-2 다음 회사 ID must be C001")

    is_current = (state, final_state) == ("CURRENT", "CURRENT")
    if is_current:
        if not active_names:
            issues.append("CURRENT CA-MASTER-2 requires at least one ACTIVE company")
        _v2_validate_current_final(text, active_names, active_ids, issues)
    else:
        if ACTIVE_FINAL_BEGIN in text or ACTIVE_FINAL_END in text:
            issues.append("non-CURRENT Master must not claim an active final-result set")

    return issues


def validate_text(text: str) -> list[str]:
    schema = _master_schema(text)
    if schema == MASTER_SCHEMA_V2:
        return _validate_v2_text(text)
    return _validate_v1_text(text)


def _active_identity_map_for_transition(text: str) -> dict[str, str]:
    if _master_schema(text) == MASTER_SCHEMA_V2:
        return _active_company_identity_map(text)
    return _company_identity_map(text)


def _company_detail_block(text: str, cid: str) -> str | None:
    visible = _without_html_comments(text)
    pattern = rf"^#\s+{re.escape(cid)}\.\s+.*?(?=^#\s+.+$|\Z)"
    m = re.search(pattern, visible, re.M | re.S)
    return m.group(0).strip() if m else None


def _reviewed_fingerprints_by_cid(text: str) -> dict[str, set[str]]:
    result: dict[str, set[str]] = {}
    if _master_schema(text) != MASTER_SCHEMA_V2:
        return result
    for row in _reviewed_baseline_rows(text):
        if row.get("Posting Review State", "").strip() != "REVIEWED":
            continue
        cid = row.get("C-ID", "").strip()
        fp = row.get("Posting Fingerprint", "").strip()
        if cid and fp:
            result.setdefault(cid, set()).add(fp)
    return result


def validate_review_complete_transition(
    before_text: str,
    after_text: str,
    target_ids: set[str] | None = None,
) -> list[str]:
    """Validate explicit REVIEW_COMPLETE compaction/migration without inventing posting facts."""
    issues: list[str] = []
    before_issues = validate_text(before_text)
    after_issues = validate_text(after_text)
    if before_issues:
        issues.extend(f"before Master invalid: {x}" for x in before_issues)
    if after_issues:
        issues.extend(f"after Master invalid: {x}" for x in after_issues)
    if before_issues or after_issues:
        return issues

    before_schema = _master_schema(before_text)
    after_schema = _master_schema(after_text)
    if before_schema not in {MASTER_SCHEMA_V1, MASTER_SCHEMA_V2}:
        issues.append(f"review-complete before Master must be CA-MASTER-1 or CA-MASTER-2; got {before_schema!r}")
    if after_schema != MASTER_SCHEMA_V2:
        issues.append("review-complete after Master must be CA-MASTER-2")
    if issues:
        return issues

    before_control = _control_metadata_region(_without_html_comments(before_text))
    after_control = _control_metadata_region(_without_html_comments(after_text))
    before_revision = int(_field(before_control, "Master Revision"))
    after_revision = int(_field(after_control, "Master Revision"))
    if after_revision <= before_revision:
        issues.append(
            f"review-complete Master Revision must strictly increase; before={before_revision}, after={after_revision}"
        )

    after_pair = (_field(after_control, "문서 상태"), _field(after_control, "전체 최종비교 상태"))
    if after_pair != ("ACCUMULATING", "NOT_BUILT"):
        issues.append("review-complete after Master must persist ACCUMULATING/NOT_BUILT")
    if _field(after_control, "전체 최종비교 마지막 갱신 시점") != "NONE":
        issues.append("review-complete must reset final-comparison last-updated to NONE")
    if ACTIVE_FINAL_BEGIN in after_text or ACTIVE_FINAL_END in after_text:
        issues.append("review-complete must remove the old active final-result set")

    before_active = _active_identity_map_for_transition(before_text)
    after_active = _active_identity_map_for_transition(after_text)
    if target_ids is None:
        before_pair = (_field(before_control, "문서 상태"), _field(before_control, "전체 최종비교 상태"))
        if before_pair != ("CURRENT", "CURRENT"):
            issues.append("selector-free review-complete requires CURRENT/CURRENT before Master")
        selected = set(before_active)
    else:
        selected = set(target_ids)
        invalid = selected - set(before_active)
        if invalid:
            issues.append(f"review-complete target must be an ACTIVE C-ID before mutation; invalid target(s): {sorted(invalid)}")

    expected_after_active = set(before_active) - selected
    if set(after_active) != expected_after_active:
        issues.append(
            "review-complete ACTIVE scope mismatch; "
            f"expected {sorted(expected_after_active)}, got {sorted(after_active)}"
        )
    for cid in expected_after_active:
        if after_active.get(cid) != before_active.get(cid):
            issues.append(f"untargeted ACTIVE company identity changed for {cid}")
        before_detail = _company_detail_block(before_text, cid)
        after_detail = _company_detail_block(after_text, cid)
        if before_detail != after_detail:
            issues.append(f"untargeted ACTIVE detail changed during review-complete for {cid}")

    before_registry = _stable_company_identity_map(before_text)
    after_registry = _stable_company_identity_map(after_text)
    if set(before_registry) != set(after_registry):
        issues.append(
            "review-complete must not allocate or delete global company identities; "
            f"before={sorted(before_registry)}, after={sorted(after_registry)}"
        )
    for cid, name in before_registry.items():
        if cid in after_registry and after_registry[cid] != name:
            issues.append(f"stable company identity changed/reassigned for {cid}: {name!r} -> {after_registry[cid]!r}")

    before_reviewed = _reviewed_fingerprints_by_cid(before_text)
    after_reviewed = _reviewed_fingerprints_by_cid(after_text)
    for cid in selected & set(before_active):
        if cid not in after_reviewed or not after_reviewed[cid]:
            issues.append(f"review-complete target {cid} missing REVIEWED baseline posting record")
            continue
        if before_schema == MASTER_SCHEMA_V2 and not (after_reviewed[cid] - before_reviewed.get(cid, set())):
            issues.append(f"review-complete target {cid} must add a new REVIEWED posting fingerprint to baseline")
        if cid in after_active:
            issues.append(f"review-complete target {cid} must not remain ACTIVE after compaction")

    if before_schema == MASTER_SCHEMA_V2:
        before_last = _field(before_control, "마지막 발급 회사 ID")
        before_next = _field(before_control, "다음 회사 ID")
    else:
        before_last = _field(before_control, "마지막 회사 ID")
        before_next = _field(before_control, "다음 회사 ID")
    after_last = _field(after_control, "마지막 발급 회사 ID")
    after_next = _field(after_control, "다음 회사 ID")
    if (before_last, before_next) != (after_last, after_next):
        issues.append(
            "review-complete must preserve last-issued/next-ID allocation; "
            f"before={before_last}/{before_next}, after={after_last}/{after_next}"
        )

    return issues

def _is_order_preserving_subsequence(before_names: list[str], after_names: list[str]) -> bool:
    cursor = 0
    for name in after_names:
        while cursor < len(before_names) and before_names[cursor] != name:
            cursor += 1
        if cursor == len(before_names):
            return False
        cursor += 1
    return True



def _historical_posting_keys(text: str) -> set[tuple[str, str, str]]:
    if _master_schema(text) != MASTER_SCHEMA_V2:
        return set()
    keys: set[tuple[str, str, str]] = set()
    for row in _reviewed_baseline_rows(text):
        cid = row.get("C-ID", "").strip()
        fp = row.get("Posting Fingerprint", "").strip()
        state = row.get("Posting Review State", "").strip()
        if cid and fp and state:
            keys.add((cid, fp, state))
    return keys


def _validate_v2_final_purge_transition(before_text: str, after_text: str) -> list[str]:
    issues: list[str] = []
    before_issues = validate_text(before_text)
    after_issues = validate_text(after_text)
    if before_issues:
        issues.extend(f"before Master invalid: {x}" for x in before_issues)
    if after_issues:
        issues.extend(f"after Master invalid: {x}" for x in after_issues)
    if before_issues or after_issues:
        return issues

    before_control = _control_metadata_region(_without_html_comments(before_text))
    after_control = _control_metadata_region(_without_html_comments(after_text))
    before_revision = int(_field(before_control, "Master Revision"))
    after_revision = int(_field(after_control, "Master Revision"))
    if after_revision <= before_revision:
        issues.append(
            f"final purge Master Revision must strictly increase; before={before_revision}, after={after_revision}"
        )

    before_active = _active_company_identity_map(before_text)
    after_active = _active_company_identity_map(after_text)
    unknown = set(after_active) - set(before_active)
    if unknown:
        issues.append(f"v2 final purge ACTIVE survivors must be a subset of prior ACTIVE IDs; unexpected: {sorted(unknown)}")
    for cid, name in after_active.items():
        if before_active.get(cid) != name:
            issues.append(
                f"v2 final purge must preserve stable survivor C-ID identity; {cid}: "
                f"before={before_active.get(cid)!r}, after={name!r}"
            )

    before_registry = _stable_company_identity_map(before_text)
    after_registry = _stable_company_identity_map(after_text)
    if set(before_registry) != set(after_registry):
        issues.append(
            "v2 final purge must preserve the stable company identity registry without renumber/delete; "
            f"before={sorted(before_registry)}, after={sorted(after_registry)}"
        )
    for cid, name in before_registry.items():
        if cid in after_registry and after_registry[cid] != name:
            issues.append(f"v2 final purge stable identity changed/reassigned for {cid}")

    before_last = _field(before_control, "마지막 발급 회사 ID")
    before_next = _field(before_control, "다음 회사 ID")
    after_last = _field(after_control, "마지막 발급 회사 ID")
    after_next = _field(after_control, "다음 회사 ID")
    if (after_last, after_next) != (before_last, before_next):
        issues.append(
            "v2 final purge must preserve last-issued/next-ID allocation; "
            f"before={before_last}/{before_next}, after={after_last}/{after_next}"
        )

    if not _historical_posting_keys(before_text).issubset(_historical_posting_keys(after_text)):
        issues.append("v2 final purge must preserve existing REVIEWED/historical baseline records")

    after_pair = (_field(after_control, "문서 상태"), _field(after_control, "전체 최종비교 상태"))
    if after_active:
        if after_pair != ("CURRENT", "CURRENT"):
            issues.append("v2 final purge with ACTIVE survivors must persist CURRENT/CURRENT")
    else:
        if after_pair != ("ACCUMULATING", "NOT_BUILT"):
            issues.append("v2 zero-ACTIVE final purge must persist ACCUMULATING/NOT_BUILT")

    removed = set(before_active) - set(after_active)
    if after_active:
        block_issues: list[str] = []
        block = _active_final_block(after_text, block_issues)
        issues.extend(block_issues)
        if block is not None:
            visible = _without_html_comments(block)
            for cid in removed:
                name = before_active[cid]
                if re.search(rf"\b{re.escape(cid)}\b", visible) or (name and name in visible):
                    issues.append(f"removed ACTIVE company remains in active final-result set: {cid} {name}")
    return issues


def validate_final_purge_transition(before_text: str, after_text: str) -> list[str]:
    """Validate a final-only purge transition without deciding factual posting freshness."""
    before_schema = _master_schema(before_text)
    after_schema = _master_schema(after_text)
    if before_schema == MASTER_SCHEMA_V2 and after_schema == MASTER_SCHEMA_V2:
        return _validate_v2_final_purge_transition(before_text, after_text)
    if before_schema != after_schema:
        return ["final purge must not implicitly change Master schema; migrate through REVIEW_COMPLETE"]
    issues: list[str] = []
    before_issues = validate_text(before_text)
    after_issues = validate_text(after_text)

    before_control = _control_metadata_region(_without_html_comments(before_text))
    after_control = _control_metadata_region(_without_html_comments(after_text))
    before_records = _raw_company_heading_records(before_text)
    after_records = _raw_company_heading_records(after_text)

    if not after_records:
        after_pair = (
            _field(after_control, "문서 상태"),
            _field(after_control, "전체 최종비교 상태"),
        )
        if after_pair != ("ACCUMULATING", "NOT_BUILT"):
            issues.append(
                "zero-survivor final purge must persist an empty ACCUMULATING/NOT_BUILT Master"
            )

    if before_issues:
        issues.extend(f"before Master invalid: {x}" for x in before_issues)
    if after_issues:
        issues.extend(f"after Master invalid: {x}" for x in after_issues)
    if before_issues or after_issues:
        return issues

    before_revision = int(_field(before_control, "Master Revision"))
    after_revision = int(_field(after_control, "Master Revision"))
    if after_revision <= before_revision:
        issues.append(
            "final purge Master Revision must strictly increase; "
            f"before={before_revision}, after={after_revision}"
        )

    after_pair = (
        _field(after_control, "문서 상태"),
        _field(after_control, "전체 최종비교 상태"),
    )
    if after_records:
        if after_pair != ("CURRENT", "CURRENT"):
            issues.append("successful final purge with survivors must persist CURRENT/CURRENT")
    elif after_pair != ("ACCUMULATING", "NOT_BUILT"):
        issues.append("zero-survivor final purge must persist ACCUMULATING/NOT_BUILT")

    before_names = [name.split(" — ", 1)[0].strip() for _, name in before_records]
    after_names = [name.split(" — ", 1)[0].strip() for _, name in after_records]

    unknown_names = [name for name in after_names if name not in before_names]
    if unknown_names:
        issues.append(
            "final purge after company set must be a survivor subset of before Master; "
            f"not present before: {unknown_names}"
        )
    elif len(after_names) > len(before_names):
        issues.append("final purge after company set must be a survivor subset of before Master")
    elif not _is_order_preserving_subsequence(before_names, after_names):
        issues.append("final purge survivors must preserve relative order as a subsequence of before Master")

    expected_after_ids = [_canonical_cid(i) for i in range(1, len(after_records) + 1)]
    if [cid for cid, _ in after_records] != expected_after_ids:
        issues.append("final purge survivor IDs must be compact contiguous C001..C00N")

    remaining = list(after_names)
    deleted_names: list[str] = []
    for name in before_names:
        if remaining and name == remaining[0]:
            remaining.pop(0)
        else:
            deleted_names.append(name)

    if after_records:
        block_issues: list[str] = []
        final_block = _active_final_block(after_text, block_issues)
        issues.extend(block_issues)
        if final_block is not None:
            visible_final = _without_html_comments(final_block)
            for name in deleted_names:
                if name and name in visible_final:
                    issues.append(f"deleted company remains in active final-result set: {name}")

    return issues



def _validate_v2_accumulation_transition(before_text: str, after_text: str) -> list[str]:
    issues: list[str] = []
    before_issues = validate_text(before_text)
    after_issues = validate_text(after_text)
    if before_issues:
        issues.extend(f"before Master invalid: {x}" for x in before_issues)
    if after_issues:
        issues.extend(f"after Master invalid: {x}" for x in after_issues)
    if before_issues or after_issues:
        return issues

    before_control = _control_metadata_region(_without_html_comments(before_text))
    after_control = _control_metadata_region(_without_html_comments(after_text))
    before_revision = int(_field(before_control, "Master Revision"))
    after_revision = int(_field(after_control, "Master Revision"))
    if after_revision <= before_revision:
        issues.append(
            f"Master Revision must strictly increase from previous Canonical; before={before_revision}, after={after_revision}"
        )

    before_registry = _stable_company_identity_map(before_text)
    after_registry = _stable_company_identity_map(after_text)
    missing = set(before_registry) - set(after_registry)
    if missing:
        issues.append(f"v2 accumulation must preserve stable company registry; missing IDs: {sorted(missing)}")
    for cid, name in before_registry.items():
        if cid in after_registry and after_registry[cid] != name:
            issues.append(
                f"existing company ID {cid} appears reassigned/identity-changed: {name!r} -> {after_registry[cid]!r}"
            )

    new_ids = sorted(set(after_registry) - set(before_registry), key=lambda c: int(c[1:]))
    before_last = _field(before_control, "마지막 발급 회사 ID")
    before_next = _field(before_control, "다음 회사 ID")
    after_last = _field(after_control, "마지막 발급 회사 ID")
    after_next = _field(after_control, "다음 회사 ID")

    if new_ids:
        next_num = _validate_cid_token(before_next or "", "prior 다음 회사 ID", issues)
        if next_num is not None:
            expected = [_canonical_cid(next_num + i) for i in range(len(new_ids))]
            if new_ids != expected:
                issues.append(
                    f"new company allocation must use monotonic prior next ID sequence; expected {expected}, got {new_ids}"
                )
            expected_last = expected[-1]
            expected_next = _canonical_cid(next_num + len(new_ids))
            if after_last != expected_last or after_next != expected_next:
                issues.append(
                    "new company allocation metadata mismatch; "
                    f"expected last-issued/next {expected_last}/{expected_next}, got {after_last}/{after_next}"
                )
    else:
        if (after_last, after_next) != (before_last, before_next):
            issues.append(
                "reactivation/existing-company accumulation must not consume a new global ID; "
                f"allocation changed {before_last}/{before_next} -> {after_last}/{after_next}"
            )

    before_pair = (_field(before_control, "문서 상태"), _field(before_control, "전체 최종비교 상태"))
    after_pair = (_field(after_control, "문서 상태"), _field(after_control, "전체 최종비교 상태"))
    if before_pair == ("ACCUMULATING", "NOT_BUILT"):
        expected_pair = ("ACCUMULATING", "NOT_BUILT")
    elif before_pair in {
        ("CURRENT", "CURRENT"),
        ("STALE_AFTER_NEW_COMPANY", "STALE_AFTER_NEW_COMPANY"),
    }:
        expected_pair = ("STALE_AFTER_NEW_COMPANY", "STALE_AFTER_NEW_COMPANY")
    else:
        expected_pair = None
    if expected_pair is not None and after_pair != expected_pair:
        issues.append(
            f"v2 accumulation must persist state pair {expected_pair[0]}/{expected_pair[1]}; "
            f"got {after_pair[0]}/{after_pair[1]}"
        )
    if expected_pair == ("STALE_AFTER_NEW_COMPANY", "STALE_AFTER_NEW_COMPANY"):
        before_updated = _field(before_control, "전체 최종비교 마지막 갱신 시점")
        after_updated = _field(after_control, "전체 최종비교 마지막 갱신 시점")
        if after_updated != before_updated:
            issues.append(
                "STALE_AFTER_NEW_COMPANY accumulation must preserve the previous final-comparison 갱신 시점"
            )
    return issues


def validate_accumulation_transition(before_text: str, after_text: str) -> list[str]:
    """Reject accumulation that violates revision, state, or existing global-company continuity."""
    before_schema = _master_schema(before_text)
    after_schema = _master_schema(after_text)
    if before_schema == MASTER_SCHEMA_V2 and after_schema == MASTER_SCHEMA_V2:
        return _validate_v2_accumulation_transition(before_text, after_text)
    if before_schema != after_schema:
        return ["routine accumulation must not change Master schema; use REVIEW_COMPLETE for CA-MASTER-1 -> CA-MASTER-2 migration"]
    issues: list[str] = []
    before_issues = validate_text(before_text)
    after_issues = validate_text(after_text)
    if before_issues:
        issues.extend(f"before Master invalid: {x}" for x in before_issues)
    if after_issues:
        issues.extend(f"after Master invalid: {x}" for x in after_issues)
    if before_issues or after_issues:
        return issues

    before_visible = _without_html_comments(before_text)
    after_visible = _without_html_comments(after_text)
    before_control = _control_metadata_region(before_visible)
    after_control = _control_metadata_region(after_visible)

    before_revision = int(_field(before_control, "Master Revision"))
    after_revision = int(_field(after_control, "Master Revision"))
    if after_revision <= before_revision:
        issues.append(
            f"Master Revision must strictly increase from previous Canonical; before={before_revision}, after={after_revision}"
        )

    before_ids = _company_headings(before_text)
    after_ids = _company_headings(after_text)
    if len(after_ids) < len(before_ids):
        issues.append("accumulation must not delete existing company IDs")
        return issues
    if after_ids[:len(before_ids)] != before_ids:
        issues.append("accumulation must preserve the existing company ID sequence without renumbering")

    before_identity = _company_identity_map(before_text)
    after_identity = _company_identity_map(after_text)
    for cid in before_ids:
        if after_identity.get(cid) != before_identity.get(cid):
            issues.append(
                f"existing company ID {cid} appears renumbered/reassigned: "
                f"{before_identity.get(cid)!r} -> {after_identity.get(cid)!r}"
            )

    if len(after_ids) > len(before_ids):
        before_state = _field(before_control, "문서 상태")
        before_final = _field(before_control, "전체 최종비교 상태")
        after_state = _field(after_control, "문서 상태")
        after_final = _field(after_control, "전체 최종비교 상태")
        after_pair = (after_state, after_final)

        if (before_state, before_final) == ("ACCUMULATING", "NOT_BUILT"):
            expected_pair = ("ACCUMULATING", "NOT_BUILT")
        elif (before_state, before_final) in {
            ("CURRENT", "CURRENT"),
            ("STALE_AFTER_NEW_COMPANY", "STALE_AFTER_NEW_COMPANY"),
        }:
            expected_pair = ("STALE_AFTER_NEW_COMPANY", "STALE_AFTER_NEW_COMPANY")
        else:
            expected_pair = None

        if expected_pair is not None and after_pair != expected_pair:
            issues.append(
                f"new-company accumulation must persist state pair {expected_pair[0]}/{expected_pair[1]}; got {after_state}/{after_final}"
            )

        if expected_pair == ("STALE_AFTER_NEW_COMPANY", "STALE_AFTER_NEW_COMPANY"):
            before_final_updated = _field(before_control, "전체 최종비교 마지막 갱신 시점")
            after_final_updated = _field(after_control, "전체 최종비교 마지막 갱신 시점")
            if after_final_updated != before_final_updated:
                issues.append(
                    "STALE_AFTER_NEW_COMPANY accumulation must preserve the previous final-comparison 갱신 시점; "
                    f"before={before_final_updated!r}, after={after_final_updated!r}"
                )

    return issues


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("master")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--previous", help="previous Canonical Master for accumulation transition validation")
    group.add_argument("--final-previous", help="previous Canonical Master for final-purge transition validation")
    group.add_argument("--review-previous", help="previous Canonical Master for REVIEW_COMPLETE transition validation")
    ap.add_argument("--review-target", action="append", default=[], help="target C-ID; repeat for partial REVIEW_COMPLETE")
    args = ap.parse_args()
    text = Path(args.master).read_text(encoding="utf-8")
    issues = validate_text(text)
    if args.previous:
        before = Path(args.previous).read_text(encoding="utf-8")
        issues.extend(validate_accumulation_transition(before, text))
    if args.final_previous:
        before = Path(args.final_previous).read_text(encoding="utf-8")
        issues.extend(validate_final_purge_transition(before, text))
    if args.review_target and not args.review_previous:
        issues.append("--review-target requires --review-previous")
    if args.review_previous:
        before = Path(args.review_previous).read_text(encoding="utf-8")
        targets = set(args.review_target) or None
        issues.extend(validate_review_complete_transition(before, text, targets))
    if issues:
        for issue in issues:
            print("FAIL:", issue)
        return 1
    print("PASS: Canonical Master structural contract")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
