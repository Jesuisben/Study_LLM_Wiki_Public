from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'SKILL.md'


def text():
    return SKILL.read_text(encoding='utf-8')


def test_skill_exists():
    assert SKILL.exists()


def test_frontmatter_and_trigger_scope():
    t = text()
    assert t.startswith('---\n')
    assert 'name: company-interview-prep' in t
    assert '면접' in t and '회사' in t


def test_identifier_is_not_blindly_promoted_to_official_term():
    t = text()
    assert 'AppRoutes.tsx' in t
    assert '공식 파일명' in t
    assert '프로젝트 고유' in t or '프로젝트에서 붙인' in t
    assert 'SecurityConfig.java' in t


def test_recursive_jargon_rule_exists():
    t = text()
    required = ['전문용어', '쉬운 설명', '새로 등장', '면접 표현']
    for word in required:
        assert word in t
    assert '설명되지 않은' in t


def test_evidence_labels_are_mandatory():
    t = text()
    for label in ['[회사 확인]', '[지원서 확인]', '[프로젝트 확인]', '[교육/학습 확인]', '[일반 기술면접 지식]', '[일반 대비/추정]']:
        assert label in t


def test_company_specific_priority_exists():
    t = text()
    assert 'S+' in t and '/ S / A / B' in t
    assert '회사별' in t


def test_output_pipeline_is_canonical_markdown_first():
    t = text()
    assert 'Markdown' in t
    assert 'DOCX' in t and 'PDF' in t
    assert 'canonical' in t.lower() or '기준 원본' in t


def test_reference_modules_are_linked():
    t = text()
    for ref in [
        'references/source-priority.md',
        'references/evidence-audit.md',
        'references/terminology-map.md',
        'references/technical-coverage.md',
        'references/interview-question-design.md',
        'references/artifact-rules.md',
    ]:
        assert ref in t


def read_rel(path: str) -> str:
    return (ROOT / path).read_text(encoding='utf-8')


def test_generic_and_company_specific_trigger_scope():
    t = text()
    assert '범용' in t
    assert '신입' in t and '웹 개발자' in t
    assert '회사별' in t


def test_academy_baseline_reference_is_linked_and_non_replacing():
    t = text()
    assert 'references/academy-interview-baseline.md' in t
    academy = read_rel('references/academy-interview-baseline.md')
    assert '합집합' in academy
    for layer in ['Universal Core', 'Resume / Project Defense', 'Academy Baseline', 'Company Overlay']:
        assert layer in academy
    assert '대체하지' in academy


def test_question_selection_and_fact_verification_priorities_are_split():
    source = read_rel('references/source-priority.md')
    assert '질문 선택' in source and '학습 범위' in source
    assert '사실 검증' in source
    assert '기술 개념' in source
    assert '학원' in source
    assert '최종 권위' in source or '최종적인 권위' in source


def test_academy_answers_are_not_blindly_reused():
    academy = read_rel('references/academy-interview-baseline.md')
    assert '원문 질문' in academy
    assert '추천 답변' in academy
    assert '그대로' in academy and ('사용하지' in academy or '복사하지' in academy)
    assert '최신' in academy or '공식' in academy


def test_academy_labels_and_frequency_guard_exist():
    academy = read_rel('references/academy-interview-baseline.md')
    assert '[학원 질문]' in academy
    assert '[학원 빈출]' in academy
    assert '임의' in academy and ('단정' in academy or '추론' in academy)


def test_academy_coverage_states_exist():
    academy = read_rel('references/academy-interview-baseline.md')
    for state in ['✅ 충분', '△ 보강 필요', '⚠ 추가 필요']:
        assert state in academy
    assert 'coverage' in academy.lower() or '커버리지' in academy


def test_company_mode_preserves_all_four_layers():
    company = read_rel('references/company-research.md')
    for layer in ['Universal Core', 'Academy Baseline', 'Resume / Project Defense', 'Company Overlay']:
        assert layer in company
    assert '삭제' in company and ('우선순위' in company or '깊이' in company)


def test_technical_coverage_is_union_floor_not_replacement():
    coverage = read_rel('references/technical-coverage.md')
    assert '합집합' in coverage
    assert '삭제' in coverage
    for keyword in ['JPA', 'Security', 'React', 'Docker', 'AWS', 'CI/CD']:
        assert keyword in coverage


def test_artifacts_support_generic_and_company_modes_with_three_format_pipeline():
    artifact = read_rel('references/artifact-rules.md')
    assert '범용' in artifact and '회사별' in artifact
    assert 'Markdown' in artifact and 'DOCX' in artifact and 'PDF' in artifact
    assert 'canonical' in artifact.lower() or '기준 원본' in artifact
    assert 'Coverage' in artifact or 'coverage' in artifact or '커버리지' in artifact


# 2026-09-02 redesign contracts
ACADEMY_DISTINCT_QUESTIONS = [
    "Garbage Collection(가비지 컬렉션)이란 무엇인가요?",
    "자바의 GC는 어떻게 동작하나요?",
]
ACADEMY_PROMPTS = ["ajax 사용 및 장단점", "JSP, Thymeleaf", "loC 개념"]
FORBIDDEN_SPEECH_PHRASES = [
    "재현 구조를 파악",
    "기술적 맥락을 정렬",
    "문제 해결 프로세스를 전개",
    "의사결정을 고도화",
]


def test_academy_exact_question_contract():
    academy = read_rel("references/academy-interview-baseline.md")
    assert "source-exact representative" in academy.lower() or "대표 원문" in academy
    assert "raw source" in academy.lower() or "원문 근거" in academy
    assert "합성" in academy and "금지" in academy
    assert "Academy Required Pool" in academy
    assert "Academy Baseline" in academy and "Academy Original Interview Pool" in academy
    assert "새 결과물에는 `[학원 질문]`을 출력하지 않는다" in academy


def test_semantic_dedup_allows_only_equivalent_answer_contracts():
    academy = read_rel('references/academy-interview-baseline.md')
    design = read_rel('references/interview-question-design.md')
    combined = academy + '\n' + design
    for token in ['semantic','same intent','required answer components','required depth','source-exact','raw source']:
        assert token.lower() in combined.lower(), token


def test_related_but_distinct_questions_remain_separate():
    design = read_rel('references/interview-question-design.md')
    for pair in [
        ('GC definition', 'GC mechanism'),
        ('developer-transition reason', 'current motivation'),
        ('generic MVC', 'Spring MVC flow'),
        ('REST concept', 'REST usage frequency'),
    ]:
        assert pair[0] in design and pair[1] in design


def test_pure_approval_gate_contract():
    t = text()
    for token in ["PERSONALIZED ANSWER WORKSHOP","FINAL PRE-RUN READY CHECK","MARKDOWN PRODUCTION APPROVAL","MARKDOWN PRODUCTION"]:
        assert token in t, token
    assert "LOCKED" in t and "DEFERRED" in t
    assert "MARKDOWN PRODUCTION 이후" in t


def test_zero_prerequisite_contract():
    coverage = read_rel("references/technical-coverage.md")
    for token in ["Zero-Prerequisite", "full English name", "한글", "왜", "선행", "Bean", "DI", "HTTP Header", "JWT", "JVM", "JPA", "IoC", "REST", "CI/CD"]:
        assert token in coverage, token


def test_question_intent_first_contract():
    q = read_rel("references/interview-question-design.md")
    assert "본질문" in q and "먼저" in q
    assert "DI란 무엇인가요?" in q
    assert "프로젝트에서는 DI를 어떻게 사용했나요?" in q
    assert "꼬리질문" in q


def test_spoken_answer_style_contract():
    q = read_rel("references/interview-question-design.md")
    assert "면접에서 이렇게 답하기" in q
    assert "말" in q and ("구어" in q or "입으로" in q or "spoken" in q.lower())
    for phrase in FORBIDDEN_SPEECH_PHRASES:
        assert phrase in q
    assert "금지" in q or "사용하지" in q


def test_evidence_safety_contract():
    e = read_rel("references/evidence-audit.md")
    for state in ["교육에서 학습함", "프로젝트에서 사용됨", "사용자가 직접 담당함", "팀원이 담당했지만 사용자가 구조를 이해함"]:
        assert state in e, state
    for personal in ["성격", "단점", "감정", "갈등", "어려움", "선택 이유", "행동", "의견"]:
        assert personal in e, personal
    assert "창작" in e or "만들어내" in e


def test_company_mode_retains_academy_common_pool():
    company = read_rel("references/company-research.md")
    questions = read_rel("references/interview-question-design.md")
    combined = company + "\n" + questions
    for token in ["Academy", "공통", "회사별", "삭제", "Company Overlay"]:
        assert token in combined, token
    assert "S+" in combined and "S" in combined and "A" in combined and "B" in combined
    assert "Generic Canonical Coverage = Academy Required Pool ∪ Resume / Project Defense ∪ Universal Web Developer Core ∪ Additional Generic Questions" in company
    assert "Company Coverage = Generic Canonical Coverage ∪ Company Overlay" in company
    assert "Generic Canonical Coverage = Academy Required Pool ∪ Resume / Project Defense ∪ Universal Web Developer Core ∪ Additional Generic Questions" in text()
    assert "Company Coverage = Generic Canonical Coverage ∪ Company Overlay" in text()


def test_academy_script_handling_contract():
    academy = read_rel("references/academy-interview-baseline.md")
    for item_type in ["원문 질문", "원문 면접 prompt/주제", "학원 제공 답변/스크립트", "권고문/주의사항/예시"]:
        assert item_type in academy, item_type
    assert "검증" in academy and ("교정" in academy or "수정" in academy)


def test_artifact_parity_contract():
    artifact = read_rel("references/artifact-rules.md")
    for token in ["Markdown", "DOCX", "PDF", "canonical", "academy question", "prompt", "spoken", "follow-up", "Evidence", "Priority Map"]:
        assert token.lower() in artifact.lower(), token
    assert "regenerate" in artifact.lower() or "재생성" in artifact


def test_academy_prompt_preservation_contract():
    academy = read_rel("references/academy-interview-baseline.md")
    for prompt in ACADEMY_PROMPTS:
        assert prompt in academy, prompt
    assert "[학원 원문 항목]" in academy
    assert "[추가 예상 질문]" in academy
    assert "IoC" in academy and "loC" in academy


def test_existing_capabilities_regression_floor():
    combined = "\n".join([text(),read_rel("references/evidence-audit.md"),read_rel("references/terminology-map.md"),read_rel("references/interview-question-design.md"),read_rel("references/technical-coverage.md")])
    for token in ["내 코드에서 정식 용어로", "Evidence Label", "Application Defense Audit", "Evidence Audit", "framework", "프로젝트 방어", "모의면접"]:
        assert token.lower() in combined.lower(), token


def test_company_priority_authority_contract():
    source = read_rel("references/source-priority.md")
    company = read_rel("references/company-research.md")
    combined = source + "\n" + company
    for token in ["공식", "채용공고", "실제 업무", "S+", "S", "A", "B"]:
        assert token in combined, token
    assert "학원" in combined and "삭제" in combined
    assert "[일반 대비/추정]" in combined


def test_preflight_completeness_contract():
    t = text()
    assert "PREFLIGHT" in t
    assert "자료" in t and ("먼저" in t or "전수" in t)
    assert "묶" in t or "batch" in t.lower()
    assert "gap" in t.lower() or "부족" in t
    assert "제작을 시작할까요?" in t


def test_temporal_truth_contract():
    company = read_rel("references/company-research.md")
    for token in ["현재", "공식", "희망연봉", "예정", "완료", "시점"]:
        assert token in company, token
    assert "timestamp" in company.lower() or "타임스탬프" in company or "업로드" in company


def test_evidence_depth_contract():
    e = read_rel("references/evidence-audit.md")
    for token in ["PDF", "슬라이드", "시각", "GitHub", "저장소 존재", "개인 구현", "Private"]:
        assert token in e, token
    assert "접근" in e and ("주장" in e or "확인" in e)


def test_artifact_pipeline_requires_user_approval_between_stages():
    artifact = read_rel('references/artifact-rules.md')
    order = ['Markdown approval','PDF generation','PDF user review','DOCX generation']
    positions = [artifact.index(token) for token in order]
    assert positions == sorted(positions)
    assert 'Do not create PDF or DOCX before Markdown approval' in artifact
    assert 'Do not create DOCX before PDF user review' in artifact


def test_markdown_content_change_marks_derived_artifacts_stale():
    artifact = read_rel('references/artifact-rules.md')
    for token in ['STALE', 'content change', 'regenerate', 'Markdown -> PDF', 'Markdown -> DOCX']:
        assert token.lower() in artifact.lower(), token


def test_pdf_uses_obsidian_light_reading_mode_as_fidelity_reference():
    artifact = read_rel('references/artifact-rules.md')
    for token in ['Obsidian', 'Light', 'reading-mode', 'code block', 'blockquote', 'table', 'Korean glyph', 'non-italic', 'orphaned heading', 'clipping']:
        assert token.lower() in artifact.lower(), token


def test_runtime_no_longer_requires_exact_duplicate_only_dedup():
    combined = '\n'.join([read_rel('SKILL.md'),read_rel('references/academy-interview-baseline.md'),read_rel('tests/scenarios.md')])
    assert '완전 동일 중복만' not in combined
    assert 'Preflight가 끝난 뒤 `응` -> RUNNING' not in combined
    assert 'gap이 없으면 바로 Pure Approval gate' not in combined
    assert 'DEFERRED_COMPANY로 표시하고' not in combined
    assert 'same intent' in combined.lower()
    assert 'required answer components' in combined.lower()
    assert 'required depth' in combined.lower()
