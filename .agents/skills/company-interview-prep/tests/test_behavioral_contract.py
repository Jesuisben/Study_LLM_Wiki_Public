from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LINTER = ROOT / 'scripts' / 'lint_interview_markdown.py'


def run_lint(markdown: str, *extra: str):
    assert LINTER.exists(), 'runtime markdown linter must exist'
    with tempfile.NamedTemporaryFile('w', suffix='.md', encoding='utf-8', delete=False) as f:
        f.write(markdown)
        path = f.name
    try:
        return subprocess.run(
            [sys.executable, str(LINTER), path, *extra],
            text=True,
            capture_output=True,
            check=False,
        )
    finally:
        Path(path).unlink(missing_ok=True)


def test_linter_rejects_candidate_voice_meta_sentence():
    md = '''### Q. 가장 자신 있는 영역은 무엇인가요?\n#### 면접에서 이렇게 답하기\n> Java와 Spring Boot를 가장 많이 공부했습니다. 실제 지원 직무가 정해지면 회사에 맞춰 답하겠습니다.\n'''
    r = run_lint(md)
    assert r.returncode != 0
    assert 'candidate_voice' in (r.stdout + r.stderr)


def test_linter_rejects_unintended_markdown_italic():
    md = '''### Q. 자기소개\n#### 면접에서 이렇게 답하기\n> *안녕하세요. 이현민입니다.*\n'''
    r = run_lint(md)
    assert r.returncode != 0
    assert 'italic' in (r.stdout + r.stderr).lower()


def test_linter_rejects_rejected_phrase_file():
    md = '''### Q. 포부\n#### 면접에서 이렇게 답하기\n> 저는 24시간 대기하는 자세로 일하겠습니다.\n'''
    with tempfile.NamedTemporaryFile('w', suffix='.txt', encoding='utf-8', delete=False) as f:
        f.write('24시간 대기\n')
        rejected = f.name
    try:
        r = run_lint(md, '--rejected-phrases', rejected)
    finally:
        Path(rejected).unlink(missing_ok=True)
    assert r.returncode != 0
    assert 'rejected_phrase' in (r.stdout + r.stderr)


def test_linter_accepts_plain_candidate_voice():
    md = '''### Q. 야근과 출장이 발생할 수도 있는데 어떻게 생각합니까?\n#### 면접에서 이렇게 답하기\n> 네, 업무상 필요한 야근이나 출장은 할 수 있습니다. 프로젝트 일정상 필요한 때에는 수업이 끝난 뒤 남아서 작업한 경험도 있습니다.\n'''
    r = run_lint(md)
    assert r.returncode == 0, r.stdout + r.stderr

def test_linter_rejects_meta_sentence_in_followup_answer_section():
    md = '''### Q. 프로젝트 질문\n#### 꼬리질문과 추천 답변\n**꼬리질문. 정확히 어떻게 구현했나요?**\n\n> 면접 전에 코드를 확인하겠습니다.\n'''
    r = run_lint(md)
    assert r.returncode != 0
    assert 'candidate_voice' in (r.stdout + r.stderr)

import pytest

@pytest.mark.parametrize('phrase', [
    '이 질문은 회사마다 답이 다릅니다.',
    '답변은 세 부분으로 구성하겠습니다.',
    'Java를 가장 자신 있다고 말씀드리겠습니다.',
    '이 구조로 설명하겠습니다.',
    'Spring을 썼다고 답하겠습니다.',
    '이렇게 말하는 것이 안전합니다.',
])
def test_linter_rejects_additional_coach_voice_patterns(phrase):
    md = f'''### Q. 테스트 질문\n#### 면접에서 이렇게 답하기\n> {phrase}\n'''
    r = run_lint(md)
    assert r.returncode != 0, phrase
    assert 'candidate_voice' in (r.stdout + r.stderr), phrase

def test_linter_ignores_italic_like_syntax_inside_fenced_code():
    md = '''### 코드 예시\n```java\nString s = "*not italic*";\n```\n'''
    r = run_lint(md)
    assert r.returncode == 0, r.stdout + r.stderr

@pytest.mark.parametrize('leak', [
    'DRAFT_PROPOSED','USER_FEEDBACK_PENDING','REVISION_REQUIRED','LOCKED','READY_TO_SAY','DEFERRED_COMPANY',
    'Academy Raw Q17 -> Canonical Q08','question_id: q-17','canonical_question_id: q-08',
])
def test_linter_rejects_internal_bookkeeping_in_user_facing_markdown(leak):
    md = f'''# 면접 교재\n\n## 자기소개\n{leak}\n'''
    r = run_lint(md)
    assert r.returncode != 0
    assert 'internal_bookkeeping' in (r.stdout + r.stderr)


def test_linter_allows_internal_like_text_inside_fenced_code_example():
    md = '''# 기술 학습\n```text\nLOCKED\nquestion_id: example\n```\n'''
    r = run_lint(md)
    assert r.returncode == 0, r.stdout + r.stderr

@pytest.mark.parametrize('leak', [
    'CONFIRMED','UNKNOWN','NOT_REQUIRED','DEFERRED','PERSONALIZED_COLLABORATIVE','AUTONOMOUS_TECHNICAL',
    'Answer Collaboration Status','Full Coverage Ledger','required_slots: intro, evidence','validator_fixture: BR-37',
    'answer_collaboration_status: LOCKED','| fact_dependency_status | CONFIRMED |','| 내부 상태 | CONFIRMED |',
    'answer_status = DEFERRED','NOT_STARTED','USER_DECISION_REQUIRED','TECHNICAL_DEFINITION',
])
def test_linter_rejects_extended_internal_bookkeeping_false_negatives(leak):
    md = f'''# 면접 교재\n\n{leak}\n'''
    r = run_lint(md)
    assert r.returncode != 0, f'false negative for {leak!r}: {r.stdout + r.stderr}'
    assert 'internal_bookkeeping' in (r.stdout + r.stderr)


@pytest.mark.parametrize('study_text', [
    'SQL의 3값 논리에서는 TRUE, FALSE, UNKNOWN을 사용합니다.',
    '현재 지원 회사의 상세 연봉 범위는 확인되지 않았습니다.',
    '전체 범위를 빠짐없이 공부하는 것이 중요합니다.',
])
def test_linter_allows_human_readable_study_content_that_is_not_bookkeeping(study_text):
    md = f'''# 면접 교재\n\n{study_text}\n'''
    r = run_lint(md)
    assert r.returncode == 0, r.stdout + r.stderr

@pytest.mark.parametrize('leak', [
    'Question ID: Q17','Source ID: academy-42','Canonical Question ID: Q08','Semantic Family ID: sf-3',
    'Validator Fixture: BR-37','Test Fixture: E2E-vNext-03','Evidence Traceability ID: ev-91',
    'Runtime Metadata: revision=4','Coverage Status: COVERED','Raw to Canonical Mapping: Q17 -> Q08',
    'question_id: Q17','runtime_metadata = revision=4','Question ID Q17','question_id Q17',
])
def test_linter_rejects_human_and_snake_case_machine_metadata_labels(leak):
    md = f'''# 면접 교재\n\n{leak}\n'''
    r = run_lint(md)
    assert r.returncode != 0, f'false negative for {leak!r}: {r.stdout + r.stderr}'
    assert 'internal_bookkeeping' in (r.stdout + r.stderr)


@pytest.mark.parametrize('study_text', [
    '- TRUE\n- FALSE\n- UNKNOWN',
    '데이터베이스에서는 행이 LOCKED 상태가 되어 다른 트랜잭션이 기다릴 수 있습니다.',
    'HTTP 응답 예시에서 CONFIRMED라는 업무 도메인 상태 문자열을 사용할 수도 있습니다.',
])
def test_linter_allows_contextual_technical_use_of_generic_status_words(study_text):
    md = f'''# 기술 학습\n\n{study_text}\n'''
    r = run_lint(md)
    assert r.returncode == 0, r.stdout + r.stderr

@pytest.mark.parametrize('leak', [
    'Question-ID: Q17','QuestionID: Q17','Canonical-Question-ID: Q08','ValidatorFixture: BR-37','CoverageStatus: COVERED',
])
def test_linter_rejects_normalized_machine_metadata_label_variants(leak):
    md = f'''# 면접 교재\n\n{leak}\n'''
    r = run_lint(md)
    assert r.returncode != 0, f'false negative for {leak!r}: {r.stdout + r.stderr}'
    assert 'internal_bookkeeping' in (r.stdout + r.stderr)


def test_linter_allows_runtime_metadata_as_legitimate_technical_concept_sentence():
    md = '''# 기술 학습\n\n런타임 메타데이터(Runtime Metadata)는 프로그램 실행 중 타입이나 구조 정보를 설명할 때 쓰이는 표현입니다.\n'''
    r = run_lint(md)
    assert r.returncode == 0, r.stdout + r.stderr


def test_linter_rejects_machine_metadata_embedded_in_user_facing_sentence():
    md = '''# 면접 교재\n\n내부 추적용 QuestionID: Q17 값을 사용자에게 보여주지 않습니다.\n'''
    r = run_lint(md)
    assert r.returncode != 0, r.stdout + r.stderr
    assert 'internal_bookkeeping' in (r.stdout + r.stderr)


def test_linter_allows_runtime_metadata_colon_when_value_is_technical_prose():
    md = '''# 기술 학습\n\nRuntime Metadata: 프로그램 실행 중 사용할 수 있는 타입이나 구조 정보를 뜻합니다.\n'''
    r = run_lint(md)
    assert r.returncode == 0, r.stdout + r.stderr
