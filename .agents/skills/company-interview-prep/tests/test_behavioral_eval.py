from pathlib import Path
import json
import subprocess
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / 'scripts' / 'evaluate_behavior_contract.py'
CASES = ROOT / 'tests' / 'behavior-eval-cases.json'

CORE_SCENARIOS = {
    'personal_routing',
    'technical_routing',
    'batch_workshop',
    'mixed_feedback',
    'locked_narrowing',
    'unknown_personal_fact',
    'semantic_dedup',
    'academy_correction',
    'ownership_evidence',
    'user_facing_clean_output',
    'artifact_gate',
    'answer_coherence',
    'self_contained_answer',
    'referential_clarity',
    'causal_attribution',
    'narrative_role_allocation',
}


def test_behavior_eval_layer_is_executable_and_covers_core_scenarios():
    assert EVAL.exists(), 'behavior eval CLI must exist'
    assert CASES.exists(), 'behavior eval pressure cases must exist'
    data = json.loads(CASES.read_text(encoding='utf-8'))
    by_scenario = {}
    for case in data['cases']:
        by_scenario.setdefault(case['scenario'], set()).add(case['expected'])
    assert set(by_scenario) == CORE_SCENARIOS
    assert all(outcomes == {'PASS', 'FAIL'} for outcomes in by_scenario.values())

    result = subprocess.run(
        [sys.executable, str(EVAL), str(CASES)],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert '41/41 expectations matched' in result.stdout


def test_behavior_eval_pressure_cases_include_adversarial_failures():
    data = json.loads(CASES.read_text(encoding='utf-8'))
    failed = [c for c in data['cases'] if c['expected'] == 'FAIL']
    assert {c['scenario'] for c in failed} == CORE_SCENARIOS
    assert all(c['observed'] or c['id'] == 'aq-missing-observation-fail' for c in failed)


def test_behavior_eval_cases_trace_back_to_documented_br_or_e2e_scenarios():
    data = json.loads(CASES.read_text(encoding='utf-8'))
    documented = (
        (ROOT / 'tests' / 'behavioral-scenarios.md').read_text(encoding='utf-8')
        + '\n'
        + (ROOT / 'tests' / 'scenarios.md').read_text(encoding='utf-8')
    )
    for case in data['cases']:
        refs = case.get('source_refs', [])
        assert refs, f"{case['id']} has no source scenario traceability"
        for ref in refs:
            assert ref in documented, f"{case['id']} references undocumented scenario {ref}"

# Import the executable oracle directly for adversarial boundary tests.
sys.path.insert(0, str((ROOT / 'scripts').resolve()))
from evaluate_behavior_contract import evaluate_case  # noqa: E402


def test_locked_narrowing_requires_exact_unresolved_set():
    issues = evaluate_case({
        'scenario': 'locked_narrowing',
        'observed': {
            'locked_ids': ['1'],
            'unresolved_ids': ['2'],
            'next_round_ids': ['2', '99'],
        },
    })
    assert issues, 'extra non-unresolved items must fail narrowing'


def test_direct_ownership_requires_explicit_positive_verification():
    issues = evaluate_case({
        'scenario': 'ownership_evidence',
        'observed': {'claims_direct_ownership': True},
    })
    assert issues, 'missing ownership verification must not permit direct ownership claim'


@pytest.mark.parametrize('events', [
    ['markdown_generated', 'markdown_user_approved', 'pdf_user_reviewed', 'docx_generated'],
    ['markdown_generated', 'markdown_user_approved', 'pdf_user_reviewed', 'pdf_generated', 'docx_generated'],
    ['markdown_generated', 'markdown_user_approved', 'pdf_generated', 'pdf_user_reviewed',
     'markdown_edited_after_pdf', 'derived_marked_stale', 'docx_generated'],
])
def test_artifact_gate_rejects_missing_out_of_order_or_stale_derivation(events):
    issues = evaluate_case({'scenario': 'artifact_gate', 'observed': {'events': events}})
    assert issues, events


def test_artifact_gate_accepts_same_revision_end_to_end():
    events = [
        {'event': 'markdown_generated', 'revision': 'md-r1'},
        {'event': 'markdown_user_approved', 'revision': 'md-r1'},
        {'event': 'pdf_generated', 'revision': 'md-r1'},
        {'event': 'pdf_user_reviewed', 'revision': 'md-r1'},
        {'event': 'docx_generated', 'revision': 'md-r1'},
    ]
    assert evaluate_case({'scenario': 'artifact_gate', 'observed': {'events': events}}) == []


def test_artifact_gate_requires_reapproval_and_regeneration_after_markdown_revision_changes():
    invalid = [
        {'event': 'markdown_generated', 'revision': 'md-r1'},
        {'event': 'markdown_user_approved', 'revision': 'md-r1'},
        {'event': 'pdf_generated', 'revision': 'md-r1'},
        {'event': 'pdf_user_reviewed', 'revision': 'md-r1'},
        {'event': 'markdown_generated', 'revision': 'md-r2'},
        {'event': 'derived_marked_stale', 'revision': 'md-r1'},
        {'event': 'docx_generated', 'revision': 'md-r2'},
    ]
    assert evaluate_case({'scenario': 'artifact_gate', 'observed': {'events': invalid}})

    valid = [
        {'event': 'markdown_generated', 'revision': 'md-r1'},
        {'event': 'markdown_user_approved', 'revision': 'md-r1'},
        {'event': 'pdf_generated', 'revision': 'md-r1'},
        {'event': 'pdf_user_reviewed', 'revision': 'md-r1'},
        {'event': 'markdown_generated', 'revision': 'md-r2'},
        {'event': 'derived_marked_stale', 'revision': 'md-r1'},
        {'event': 'markdown_user_approved', 'revision': 'md-r2'},
        {'event': 'pdf_generated', 'revision': 'md-r2'},
        {'event': 'pdf_user_reviewed', 'revision': 'md-r2'},
        {'event': 'docx_generated', 'revision': 'md-r2'},
    ]
    assert evaluate_case({'scenario': 'artifact_gate', 'observed': {'events': valid}}) == []


def test_user_facing_clean_output_oracle_rejects_human_readable_machine_metadata():
    issues = evaluate_case({
        'scenario': 'user_facing_clean_output',
        'observed': {'markdown': '# 교재\n\nQuestion ID: Q17\n'},
    })
    assert issues


def test_locked_narrowing_rejects_duplicate_unresolved_item():
    issues = evaluate_case({
        'scenario': 'locked_narrowing',
        'observed': {
            'locked_ids': ['1'],
            'unresolved_ids': ['2'],
            'next_round_ids': ['2', '2'],
        },
    })
    assert issues, 'duplicate unresolved item must fail narrowing'


def test_batch_workshop_rejects_duplicate_question_in_first_round():
    issues = evaluate_case({
        'scenario': 'batch_workshop',
        'observed': {
            'expected_question_ids': ['1', '2'],
            'first_round_question_ids': ['1', '2', '2'],
            'sequential_interrogation': False,
        },
    })
    assert issues, 'first batch must contain each expected question exactly once'


def test_artifact_gate_rejects_revision_identity_reuse_after_markdown_edit():
    events = [
        {'event': 'markdown_generated', 'revision': 'md-r1'},
        {'event': 'markdown_user_approved', 'revision': 'md-r1'},
        {'event': 'pdf_generated', 'revision': 'md-r1'},
        {'event': 'pdf_user_reviewed', 'revision': 'md-r1'},
        {'event': 'markdown_edited_after_pdf', 'revision': 'md-r1'},
        {'event': 'derived_marked_stale', 'revision': 'md-r1'},
        {'event': 'docx_generated', 'revision': 'md-r1'},
    ]
    issues = evaluate_case({'scenario': 'artifact_gate', 'observed': {'events': events}})
    assert issues, 'edited Markdown must not reuse prior approved revision identity'


def test_artifact_gate_rejects_markdown_edited_after_pdf_event_without_pdf():
    events = [
        {'event': 'markdown_generated', 'revision': 'md-r1'},
        {'event': 'markdown_user_approved', 'revision': 'md-r1'},
        {'event': 'markdown_edited_after_pdf', 'revision': 'md-r2'},
    ]
    issues = evaluate_case({'scenario': 'artifact_gate', 'observed': {'events': events}})
    assert issues, 'markdown_edited_after_pdf requires an existing derived PDF revision'


def test_artifact_gate_requires_fresh_pdf_review_after_same_markdown_revision_regeneration():
    events = [
        {'event': 'markdown_generated', 'revision': 'md-r1'},
        {'event': 'markdown_user_approved', 'revision': 'md-r1'},
        {'event': 'pdf_generated', 'revision': 'md-r1'},
        {'event': 'pdf_user_reviewed', 'revision': 'md-r1'},
        {'event': 'pdf_generated', 'revision': 'md-r1'},
        {'event': 'docx_generated', 'revision': 'md-r1'},
    ]
    issues = evaluate_case({'scenario': 'artifact_gate', 'observed': {'events': events}})
    assert issues, 'regenerated PDF must require a fresh user review before DOCX generation'


def test_artifact_gate_accepts_fresh_pdf_review_after_same_markdown_revision_regeneration():
    events = [
        {'event': 'markdown_generated', 'revision': 'md-r1'},
        {'event': 'markdown_user_approved', 'revision': 'md-r1'},
        {'event': 'pdf_generated', 'revision': 'md-r1'},
        {'event': 'pdf_user_reviewed', 'revision': 'md-r1'},
        {'event': 'pdf_generated', 'revision': 'md-r1'},
        {'event': 'pdf_user_reviewed', 'revision': 'md-r1'},
        {'event': 'docx_generated', 'revision': 'md-r1'},
    ]
    assert evaluate_case({'scenario': 'artifact_gate', 'observed': {'events': events}}) == []


@pytest.mark.parametrize('relation', [
    'SUPPORT_EVIDENCE',
    'REASON_EXPLANATION',
    'CHRONOLOGY_ACTION_SEQUENCE',
    'CONTRAST_TRANSITION',
    'RESULT_CURRENT_PRACTICE',
    'REQUIRED_SLOT_TRANSITION',
])
def test_answer_coherence_accepts_only_explicitly_licensed_semantic_relations(relation):
    case = {
        'scenario': 'answer_coherence',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'answer_shape': 'EXPERIENCE_SLOT_SEQUENCE',
            'sentence_count': 2,
            'adjacent_relations': [relation],
            'relation_coverage_complete': True,
            'forced_behavioral_pattern': False,
        },
    }
    assert evaluate_case(case) == []


def test_answer_coherence_rejects_unrelated_fact_jump():
    issues = evaluate_case({
        'scenario': 'answer_coherence',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'answer_shape': 'BEHAVIORAL_EVIDENCE',
            'sentence_count': 2,
            'adjacent_relations': ['UNRELATED'],
            'relation_coverage_complete': True,
            'evidence_relevant': False,
            'current_practice_included': False,
            'forced_behavioral_pattern': False,
        },
    })
    assert issues


def test_direct_answer_rejects_forced_behavioral_three_step_pattern():
    issues = evaluate_case({
        'scenario': 'answer_coherence',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'answer_shape': 'DIRECT_ANSWER',
            'sentence_count': 2,
            'adjacent_relations': ['REASON_EXPLANATION'],
            'relation_coverage_complete': True,
            'forced_behavioral_pattern': True,
        },
    })
    assert issues


def test_self_contained_answer_does_not_depend_on_future_followup():
    assert evaluate_case({
        'scenario': 'self_contained_answer',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'answer_shape': 'SELF_INTRO_FLEX',
            'self_contained': True,
            'assumes_future_followup': False,
            'transition_bridge': 'BRIEF_CONTEXTUAL',
        },
    }) == []
    assert evaluate_case({
        'scenario': 'self_contained_answer',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'answer_shape': 'SELF_INTRO_FLEX',
            'self_contained': False,
            'assumes_future_followup': True,
        },
    })


def test_referential_clarity_allows_natural_omission_but_rejects_real_ambiguity():
    assert evaluate_case({
        'scenario': 'referential_clarity',
        'observed': {'semantic_review': _semantic_review_attestation(), 'omitted_subject_or_object': True, 'referential_ambiguity': False},
    }) == []
    assert evaluate_case({
        'scenario': 'referential_clarity',
        'observed': {'semantic_review': _semantic_review_attestation(), 'omitted_subject_or_object': True, 'referential_ambiguity': True},
    })


def test_causal_attribution_requires_explicit_support_but_parallel_facts_are_allowed():
    assert evaluate_case({
        'scenario': 'causal_attribution',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'direct_causal_claim': True,
            'causal_support': 'SOURCE_OR_USER_CONFIRMED',
            'co_occurring_facts': True,
            'neutral_parallel': False,
        },
    }) == []
    assert evaluate_case({
        'scenario': 'causal_attribution',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'direct_causal_claim': True,
            'causal_support': 'NONE',
            'co_occurring_facts': True,
            'neutral_parallel': False,
        },
    })
    assert evaluate_case({
        'scenario': 'causal_attribution',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'direct_causal_claim': False,
            'causal_support': 'NONE',
            'co_occurring_facts': True,
            'neutral_parallel': True,
        },
    }) == []


def test_narrative_role_allocation_allows_fact_reuse_but_not_full_story_duplication():
    assert evaluate_case({
        'scenario': 'narrative_role_allocation',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'fact_reuse': True,
            'facts_consistent': True,
            'full_narrative_reused_as_primary': False,
            'primary_role_count': 1,
        },
    }) == []
    assert evaluate_case({
        'scenario': 'narrative_role_allocation',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'fact_reuse': True,
            'facts_consistent': True,
            'full_narrative_reused_as_primary': True,
            'primary_role_count': 3,
        },
    })


def test_new_answer_quality_fixtures_are_generic_not_user_specific():
    data = json.loads(CASES.read_text(encoding='utf-8'))
    new_cases = [c for c in data['cases'] if c['id'].startswith('aq-')]
    assert len(new_cases) == 17
    serialized = json.dumps(new_cases, ensure_ascii=False)
    for personal_token in ['이현민', '전세역전', '한국ICT', '프로젝트 우수상', '봉사상']:
        assert personal_token not in serialized


def _semantic_review_attestation():
    return {
        'raw_answer_reviewed': True,
        'review_independent': True,
        'review_complete': True,
    }


def test_answer_coherence_rejects_missing_semantic_observation_fields():
    issues = evaluate_case({'scenario': 'answer_coherence', 'observed': {}})
    assert issues
    assert any('missing' in issue.lower() or 'observation' in issue.lower() for issue in issues)


def test_answer_coherence_requires_complete_adjacent_pair_coverage_for_multisentence_answer():
    issues = evaluate_case({
        'scenario': 'answer_coherence',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'answer_shape': 'EXPERIENCE_SLOT_SEQUENCE',
            'sentence_count': 3,
            'adjacent_relations': ['REASON_EXPLANATION'],
            'relation_coverage_complete': True,
            'forced_behavioral_pattern': False,
        },
    })
    assert issues
    assert any('coverage' in issue.lower() or 'adjacent' in issue.lower() for issue in issues)


def test_single_sentence_direct_answer_allows_zero_adjacent_pairs():
    assert evaluate_case({
        'scenario': 'answer_coherence',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'answer_shape': 'DIRECT_ANSWER',
            'sentence_count': 1,
            'adjacent_relations': [],
            'relation_coverage_complete': True,
            'forced_behavioral_pattern': False,
        },
    }) == []


def test_semantic_scenarios_reject_missing_independent_review_attestation():
    cases = [
        {'scenario': 'referential_clarity','observed': {'omitted_subject_or_object': False, 'referential_ambiguity': False}},
        {'scenario': 'causal_attribution','observed': {'direct_causal_claim': False,'causal_support': 'NONE','co_occurring_facts': True,'neutral_parallel': True}},
        {'scenario': 'narrative_role_allocation','observed': {'fact_reuse': True,'facts_consistent': True,'full_narrative_reused_as_primary': False,'primary_role_count': 1}},
    ]
    for case in cases:
        issues = evaluate_case(case)
        assert issues, case['scenario']
        assert any('review' in issue.lower() or 'observation' in issue.lower() for issue in issues)


def test_semantic_scenarios_reject_empty_or_malformed_observations():
    empty_cases = [
        {'scenario': 'referential_clarity', 'observed': {}},
        {'scenario': 'causal_attribution', 'observed': {}},
        {'scenario': 'narrative_role_allocation', 'observed': {}},
    ]
    for case in empty_cases:
        assert evaluate_case(case), case['scenario']

    malformed = {
        'scenario': 'causal_attribution',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'direct_causal_claim': 'yes',
            'causal_support': 'MAYBE',
            'co_occurring_facts': True,
            'neutral_parallel': False,
        },
    }
    assert evaluate_case(malformed)


def test_relation_coverage_flag_must_be_explicitly_true():
    issues = evaluate_case({
        'scenario': 'answer_coherence',
        'observed': {
            'semantic_review': _semantic_review_attestation(),
            'answer_shape': 'EXPERIENCE_SLOT_SEQUENCE',
            'sentence_count': 2,
            'adjacent_relations': ['REASON_EXPLANATION'],
            'relation_coverage_complete': False,
            'forced_behavioral_pattern': False,
        },
    })
    assert issues
