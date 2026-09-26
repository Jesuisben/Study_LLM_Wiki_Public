from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding='utf-8')


def test_new_reference_modules_and_runtime_validator_exist():
    for rel in [
        'references/question-answer-contract.md',
        'references/spoken-answer-gate.md',
        'references/pronunciation-policy.md',
        'templates/interview-card.md',
        'tests/behavioral-scenarios.md',
        'scripts/lint_interview_markdown.py',
    ]:
        assert (ROOT / rel).exists(), rel


def test_skill_routes_through_answer_contract_and_behavior_gates():
    t = read('SKILL.md')
    for token in [
        'Question Answer Contract',
        'Academy Guidance Binding',
        'Candidate Voice Gate',
        'Spoken Korean Gate',
        'Personal Answer Gate',
        'Follow-up Answerability Gate',
        'Personal Dependency Matrix',
        'Approved Answer Lock',
        'Rejected Phrase Lock',
        'DEFERRED_COMPANY',
        'Markdown -> DOCX',
        'Markdown -> PDF',
    ]:
        assert token in t, token


def test_personal_answer_authority_and_stale_personal_constants_contract():
    source = read('references/source-priority.md')
    academy = read('references/academy-interview-baseline.md')
    combined = source + '\n' + academy
    for token in ['Personal Answer Authority','최신 직접 지시','Approved Answer Lock','Rejected Phrase Lock','영구 canonical wording']:
        assert token in combined, token
    assert '현재 `대주제`의 Source of Truth는 기본 이력서 자기소개서의 다음 `[ ]` 문장이다.' not in academy
    assert '24시간 대기' not in academy


def test_academy_guidance_is_bound_to_main_answer_slots():
    academy = read('references/academy-interview-baseline.md')
    qa = read('references/question-answer-contract.md')
    combined = academy + '\n' + qa
    for token in ['attached_guidance_raw','Academy Guidance Binding','required slot','맡은 파트','보람','힘든','극복','User Override','Duplicate Guidance Integrity']:
        assert token in combined, token


def test_every_spoken_sentence_must_map_to_answer_scope():
    qa = read('references/question-answer-contract.md')
    for token in ['Sentence-to-Slot', 'required slot', 'optional supporting', '삭제', '꼬리질문']:
        assert token in qa, token
    assert '팀 전체 기능을 제가 했다고 말하기보다는' in qa
    assert 'FAIL' in qa


def test_candidate_voice_and_spoken_korean_are_operationalized():
    gate = read('references/spoken-answer-gate.md')
    for token in ['Candidate Voice Gate','텔레프롬프터','첫 문장','면접 전에','실제 지원 직무가 정해지면','책임 있게 대응','성장 욕심이 없다는 뜻은 아닙니다','Generic Closing Ban','Evidence Budget','Intra-answer Repetition Gate']:
        assert token in gate, token


def test_personal_question_specific_contracts_exist():
    gate = read('references/spoken-answer-gate.md')
    for token in ['자기소개','장점과 단점','단점으로는','프로젝트 맡은','야근','출장','3년','5년','10년','좌우명','희망연봉','강제 선택','A 선택 시','B 선택 시']:
        assert token in gate, token


def test_followups_require_answerability_and_unknown_detail_is_separate():
    q = read('references/interview-question-design.md')
    for token in ['Follow-up Answerability Gate','Unknown Detail Protocol','면접 전 확인 항목','ready follow-up','나중에 확인']:
        assert token in q, token


def test_company_dependent_generic_questions_are_deferred_not_faked():
    q = read('references/question-answer-contract.md')
    for token in ['DEFERRED_COMPANY', 'READY_TO_SAY', '면접에서 이렇게 답하기', 'placeholder']:
        assert token in q, token


def test_technical_korean_and_pronunciation_contract_is_explicit():
    p = read('references/pronunciation-policy.md')
    coverage = read('references/technical-coverage.md')
    combined = p + '\n' + coverage
    for token in ['Korean-first','용어·발음 먼저','English Term (한글 발음, 한국어 뜻)','JWT','제이더블유티','Prerequisite Closure Gate','request -> 요청','authentication','인증','authorization','인가']:
        assert token in combined, token


def test_artifact_pipeline_is_independent_from_markdown_and_forbids_unintended_italic():
    a = read('references/artifact-rules.md')
    for token in ['Canonical Markdown','Markdown -> DOCX','Markdown -> PDF','PDF는 DOCX','non-italic','w:i','Oblique','Italic','Noto Sans CJK KR']:
        assert token in a, token
    assert 'Markdown -> DOCX -> PDF' not in a


def test_behavioral_regressions_cover_observed_failures():
    s = read('tests/behavioral-scenarios.md')
    for case in [f'BR-{i:02d}' for i in range(1, 21)]:
        assert case in s, case
    for phrase in ['실제 지원 직무가 정해지면','책임 있게 대응하겠습니다','성장 욕심이 없다는 뜻은 아닙니다','면접 전에 코드를 확인하겠습니다','24시간 대기']:
        assert phrase in s, phrase


def test_generated_artifact_lint_is_release_gate():
    skill = read('SKILL.md')
    artifact = read('references/artifact-rules.md')
    combined = skill + '\n' + artifact
    for token in ['Generated Artifact Lint', 'Semantic Verification Matrix', '수정', '다시 검증']:
        assert token in combined, token

def test_cross_card_ledgers_prevent_stale_or_contradictory_answers():
    qa = read('references/question-answer-contract.md')
    e = read('references/evidence-audit.md')
    combined = qa + '\n' + e
    for token in ['Personal Answer Ledger', 'Answer Family Ledger', 'Cross-Card Consistency', 'stale']:
        assert token in combined, token


def test_collaboration_and_full_coverage_reference_modules_exist_and_are_linked():
    skill = read('SKILL.md')
    required = ['references/personalized-answer-workshop.md','references/coverage-verification.md']
    for rel in required:
        assert (ROOT / rel).exists(), rel
        assert rel in skill, rel


def test_new_reference_modules_have_single_clear_responsibilities():
    workshop = read('references/personalized-answer-workshop.md')
    coverage = read('references/coverage-verification.md')
    for token in ['Batch Collaborative UX', 'Free-form Feedback', 'Fact Dependency Status', 'Answer Collaboration Status', 'Approved Answer Lock']:
        assert token in workshop, token
    for token in ['Full Coverage Ledger', 'Semantic Merge Traceability', 'User-Facing Clean Output', 'material omission']:
        assert token in coverage, token


def test_personalized_workshop_precedes_final_production_and_approval():
    skill = read('SKILL.md')
    order = ['QUESTION ROUTING','PERSONALIZED ANSWER WORKSHOP','FINAL PRE-RUN READY CHECK','MARKDOWN PRODUCTION APPROVAL','MARKDOWN PRODUCTION']
    positions = [skill.index(token) for token in order]
    assert positions == sorted(positions)


def test_fact_status_and_answer_collaboration_status_are_independent():
    workshop = read('references/personalized-answer-workshop.md')
    for token in ['Fact Dependency Status','Answer Collaboration Status','Knowing a fact never locks an answer','LOCKED','DRAFT_PROPOSED','REVISION_REQUIRED']:
        assert token in workshop, token


def test_every_personalized_question_requires_collaborative_resolution():
    combined = read('SKILL.md') + '\n' + read('references/personalized-answer-workshop.md')
    assert '모든 개인화 질문' in combined or 'every personalized question' in combined.lower()
    assert 'one-question-at-a-time' in combined.lower() or '1문1답' in combined
    assert 'locked answers' in combined.lower() or '확정된 답변' in combined


def test_question_routing_uses_answer_dependency_not_heading_only():
    design = read('references/interview-question-design.md')
    for token in ['PERSONALIZED_COLLABORATIVE','AUTONOMOUS_TECHNICAL','experience','preference','usage frequency','heading','safety net']:
        assert token.lower() in design.lower(), token


def test_full_coverage_extends_beyond_academy_and_stays_internal():
    coverage = read('references/coverage-verification.md')
    for token in ['Academy', 'resume', 'application', 'project', 'portfolio', 'GitHub','learning material', 'Universal Web Developer Core', 'Company Overlay','internal verification', 'User-Facing Clean Output']:
        assert token.lower() in coverage.lower(), token


def test_claim_defense_matrix_covers_mechanism_tradeoff_and_ownership():
    evidence = read('references/evidence-audit.md')
    for token in ['Claim Defense Matrix', 'actual evidence', 'personal ownership','fundamentals', 'mechanism', 'comparison', 'failure','project application', 'trade-off']:
        assert token.lower() in evidence.lower(), token


def test_technical_truth_freshness_and_academy_correction_contract():
    source = read('references/source-priority.md')
    academy = read('references/academy-interview-baseline.md')
    combined = source + '\n' + academy
    for token in ['Technical Truth', 'Freshness', 'official documentation','version-sensitive', 'Academy correction note', 'outdated']:
        assert token.lower() in combined.lower(), token


def test_self_contained_study_and_compression_fidelity_contract():
    coverage = read('references/technical-coverage.md')
    spoken = read('references/spoken-answer-gate.md')
    combined = coverage + '\n' + spoken
    for token in ['Self-Contained Study', 'prerequisite', 'why it exists','how it works', 'confusing alternatives', 'Compression Fidelity','semantic equivalence']:
        assert token.lower() in combined.lower(), token


def test_pronunciation_is_first_occurrence_focused_not_repeated_everywhere():
    policy = read('references/pronunciation-policy.md')
    for token in ['first occurrence', 'Hash (해시)', 'Encryption (인크립션', 'Dependency Injection (디펜던시 인젝션']:
        assert token.lower() in policy.lower(), token
    assert 'every occurrence' in policy.lower() or '반복' in policy


def test_textbook_outline_contains_roadmap_and_interview_eve_review():
    path = ROOT / 'templates/textbook-outline.md'
    assert path.exists()
    outline = path.read_text(encoding='utf-8')
    for token in ['실제 공부 순서', 'S+', 'S', 'A', 'B', '면접 직전 복습']:
        assert token in outline, token


def test_learning_checks_are_limited_to_important_questions():
    design = read('references/interview-question-design.md')
    coverage = read('references/technical-coverage.md')
    combined = design + '\n' + coverage
    for token in ['이것만은 기억하기', '답 안 보고 말해보기', 'S+', 'S', 'core resume', 'project-defense']:
        assert token.lower() in combined.lower(), token
    assert 'every question' in combined.lower() or '모든 질문' in combined


def test_vnext_redesign_behavioral_scenarios_are_documented():
    scenarios = read('tests/behavioral-scenarios.md')
    required = [f'BR-{i:02d}' for i in range(21, 41)]
    for case in required:
        assert case in scenarios, case


def test_answer_quality_answer_shape_precedence_and_self_contained_contract():
    qa = read('references/question-answer-contract.md')
    for token in ['answer_shape','Answer Shape Precedence','SELF_CONTAINED_COMPLETENESS','DIRECT_ANSWER','BEHAVIORAL_EVIDENCE','EXPERIENCE_SLOT_SEQUENCE','COMPOUND_SLOT','SELF_INTRO_FLEX','required slots and Main Answer Scope','future follow-up']:
        assert token.lower() in qa.lower(), token


def test_spoken_interview_coherence_gate_contract():
    gate = read('references/spoken-answer-gate.md')
    for token in ['Spoken Interview Coherence Gate','Adjacent-Sentence Relation','SUPPORT_EVIDENCE','REASON_EXPLANATION','CHRONOLOGY_ACTION_SEQUENCE','CONTRAST_TRANSITION','RESULT_CURRENT_PRACTICE','REQUIRED_SLOT_TRANSITION','Referential Clarity','Pattern Diversity','BEHAVIORAL_EVIDENCE','DIRECT_ANSWER']:
        assert token.lower() in gate.lower(), token


def test_self_intro_uses_conditional_transition_bridge_without_followup_dependency():
    spoken = read('references/spoken-answer-gate.md')
    academy = read('references/academy-interview-baseline.md')
    combined = spoken + '\n' + academy
    for token in ['conditional transition bridge','짧게 언급','후속 질문이 반드시 나온다고 가정하지 않는다','자기소개 자체','중심축','User Override']:
        assert token.lower() in combined.lower(), token


def test_causal_attribution_gate_requires_evidence_for_direct_causation():
    evidence = read('references/evidence-audit.md')
    for token in ['Causal Attribution Gate','direct causal','source 또는 사용자','co-occurrence','parallel']:
        assert token.lower() in evidence.lower(), token


def test_narrative_role_allocation_is_distinct_from_cross_card_consistency():
    qa = read('references/question-answer-contract.md')
    workshop = read('references/personalized-answer-workshop.md')
    combined = qa + '\n' + workshop
    for token in ['Narrative Role Allocation','primary narrative role','fact reuse','full narrative','Cross-Card Consistency','Approved Answer Lock']:
        assert token.lower() in combined.lower(), token


def test_skill_wires_answer_quality_design_lock_into_production_and_verification():
    skill = read('SKILL.md')
    for token in ['answer_shape','SELF_CONTAINED_COMPLETENESS','Spoken Interview Coherence Gate','Causal Attribution Gate','Narrative Role Allocation','MARKDOWN PRODUCTION','MARKDOWN VERIFICATION']:
        assert token.lower() in skill.lower(), token


def _section(text: str, heading: str, next_heading_prefix: str = '### ') -> str:
    start = text.index(heading)
    tail = text[start + len(heading):]
    next_pos = tail.find('\n' + next_heading_prefix)
    return text[start:] if next_pos == -1 else text[start:start + len(heading) + next_pos]


def test_answer_quality_gates_are_explicitly_required_in_markdown_release_verification_section():
    skill = read('SKILL.md')
    section = _section(skill, '### MARKDOWN VERIFICATION / FINAL CROSS-ARTIFACT VERIFICATION')
    for token in ['SELF_CONTAINED_COMPLETENESS','Spoken Interview Coherence Gate','Causal Attribution Gate','Narrative Role Allocation','independent semantic review','ready-to-say','follow-up']:
        assert token.lower() in section.lower(), token


def test_semantic_verification_matrix_explicitly_requires_answer_quality_release_gates():
    rules = read('references/artifact-rules.md')
    section = _section(rules, '## Semantic Verification Matrix', '## ')
    for token in ['SELF_CONTAINED_COMPLETENESS','Spoken Interview Coherence Gate','Causal Attribution Gate','Narrative Role Allocation','independent semantic review']:
        assert token.lower() in section.lower(), token


def test_semantic_review_observation_contract_is_documented_by_responsibility():
    spoken = read('references/spoken-answer-gate.md')
    evidence = read('references/evidence-audit.md')
    workshop = read('references/personalized-answer-workshop.md')
    for token in ['semantic_review', 'raw_answer_reviewed', 'review_independent', 'review_complete','sentence_count', 'adjacent_relations', 'relation_coverage_complete','single-sentence']:
        assert token.lower() in spoken.lower(), token
    for token in ['direct_causal_claim', 'causal_support', 'co_occurring_facts', 'neutral_parallel']:
        assert token.lower() in evidence.lower(), token
    for token in ['fact_reuse', 'facts_consistent', 'full_narrative_reused_as_primary', 'primary_role_count']:
        assert token.lower() in workshop.lower(), token


def test_deterministic_oracle_is_not_claimed_to_parse_raw_answer_semantics():
    rules = read('references/artifact-rules.md')
    for token in ['raw ready-to-say text','deterministic completeness/schema/coverage oracle','does not infer semantic truth','cannot substitute']:
        assert token.lower() in rules.lower(), token
