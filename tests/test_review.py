"""试运行退出评审判定测试（S4-GO-008 样品）。

只用虚构测试数据。每个硬性条件的边界各有测试；结论三选一、
后续动作模板、签字栏只写角色、示例有条件 Go 各有测试。
"""

import pytest

from src.fixtures import (
    CONDITIONAL_GO_EVIDENCE,
    CONDITIONAL_GO_EXAMPLE,
    GO_EVIDENCE,
    NO_GO_EVIDENCE,
    SIGNATURE_ROLES,
)
from src.review import (
    CONCLUSIONS,
    HARD_CONDITIONS,
    REFERENCE_CONDITIONS,
    decide,
    evaluate_hard,
    evaluate_reference,
    follow_up_template,
    validate_example_conditional_go,
    validate_signature_block,
)
from src.templates import AGENDA, MATERIAL_PACK, MINUTES_TEMPLATE


def by_id(results, cond_id):
    return next(r for r in results if r["id"] == cond_id)


def test_hard_conditions_count_is_8():
    assert len(HARD_CONDITIONS) == 8


def test_each_hard_condition_has_threshold_and_evidence_source():
    for cond in HARD_CONDITIONS:
        assert cond["threshold"]
        assert cond["evidence_source"]


def test_reference_conditions_count_is_3():
    assert len(REFERENCE_CONDITIONS) == 3


def test_h1_p0_zero_passes_one_fails():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "open_p0": 0}), "H1")["passed"] is True
    assert by_id(evaluate_hard({**GO_EVIDENCE, "open_p0": 1}), "H1")["passed"] is False


def test_h2_p1_two_with_workaround_passes():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "open_p1": 2, "p1_without_workaround": 0}), "H2")["passed"] is True


def test_h2_p1_three_fails():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "open_p1": 3, "p1_without_workaround": 0}), "H2")["passed"] is False


def test_h2_p1_without_workaround_fails():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "open_p1": 1, "p1_without_workaround": 1}), "H2")["passed"] is False


def test_h3_availability_0995_passes_0994_fails():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "availability_7d": 0.995}), "H3")["passed"] is True
    assert by_id(evaluate_hard({**GO_EVIDENCE, "availability_7d": 0.994}), "H3")["passed"] is False


def test_h4_smoke_all_pass_only():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "smoke_passed": 48, "smoke_total": 48}), "H4")["passed"] is True
    assert by_id(evaluate_hard({**GO_EVIDENCE, "smoke_passed": 47, "smoke_total": 48}), "H4")["passed"] is False


def test_h5_backup_restore_must_succeed():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "backup_restore_success": True}), "H5")["passed"] is True
    assert by_id(evaluate_hard({**GO_EVIDENCE, "backup_restore_success": False}), "H5")["passed"] is False


def test_h6_rollback_15_passes_151_fails():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "rollback_minutes": 15}), "H6")["passed"] is True
    assert by_id(evaluate_hard({**GO_EVIDENCE, "rollback_minutes": 15.1}), "H6")["passed"] is False


def test_h7_diff_zero_or_all_explained_passes():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "migration_diff_count": 0, "migration_diff_explained": 0}), "H7")["passed"] is True
    assert by_id(evaluate_hard({**GO_EVIDENCE, "migration_diff_count": 3, "migration_diff_explained": 3}), "H7")["passed"] is True
    assert by_id(evaluate_hard({**GO_EVIDENCE, "migration_diff_count": 3, "migration_diff_explained": 2}), "H7")["passed"] is False


def test_h8_high_vuln_zero_only():
    assert by_id(evaluate_hard({**GO_EVIDENCE, "security_high_vulns": 0}), "H8")["passed"] is True
    assert by_id(evaluate_hard({**GO_EVIDENCE, "security_high_vulns": 1}), "H8")["passed"] is False


def test_decide_go_when_all_pass():
    result = decide(GO_EVIDENCE)
    assert result["conclusion"] == "Go"
    assert result["conditions"] == []
    assert result["remediations"] == []
    assert result["re_review_date_required"] is False


def test_decide_conditional_go_when_reference_shortfall():
    result = decide(CONDITIONAL_GO_EVIDENCE, {"R1": "2026-12-15", "R2": "2026-12-18"})
    assert result["conclusion"] == "有条件 Go"
    assert len(result["conditions"]) == 2
    assert {c["ref_id"] for c in result["conditions"]} == {"R1", "R2"}


def test_decide_no_go_when_hard_fails():
    result = decide(NO_GO_EVIDENCE)
    assert result["conclusion"] == "No-Go"
    assert len(result["remediations"]) == 6
    assert result["re_review_date_required"] is True


def test_decide_conditional_go_missing_deadline_raises():
    with pytest.raises(ValueError):
        decide(CONDITIONAL_GO_EVIDENCE)


def test_example_conditional_go_is_valid():
    assert validate_example_conditional_go(CONDITIONAL_GO_EXAMPLE) is True


def test_example_conditional_go_has_exactly_2_conditions_with_deadlines():
    conditions = CONDITIONAL_GO_EXAMPLE["conditions"]
    assert len(conditions) == 2
    for cond in conditions:
        assert cond["description"]
        assert cond["deadline"]


def test_example_conditional_go_hard_all_pass():
    hard = evaluate_hard(CONDITIONAL_GO_EXAMPLE["evidence"])
    assert all(r["passed"] for r in hard)


def test_example_with_one_condition_is_invalid():
    bad = {**CONDITIONAL_GO_EXAMPLE, "conditions": CONDITIONAL_GO_EXAMPLE["conditions"][:1]}
    assert validate_example_conditional_go(bad) is False


def test_conclusions_are_three():
    assert CONCLUSIONS == ("Go", "有条件 Go", "No-Go")


def test_follow_up_go_has_actions_no_re_review():
    tpl = follow_up_template("Go")
    assert len(tpl["next_actions"]) >= 2
    assert tpl["re_review_date_required"] is False
    assert tpl["deadline_required"] is False


def test_follow_up_conditional_requires_deadline():
    tpl = follow_up_template("有条件 Go")
    assert tpl["deadline_required"] is True
    assert len(tpl["next_actions"]) == 3


def test_follow_up_no_go_requires_re_review_date():
    tpl = follow_up_template("No-Go")
    assert tpl["re_review_date_required"] is True
    assert len(tpl["next_actions"]) == 3


def test_follow_up_unknown_conclusion_raises():
    with pytest.raises(ValueError):
        follow_up_template("待定")


def test_signature_role_only_passes():
    assert validate_signature_block(SIGNATURE_ROLES) is True


def test_signature_with_name_fails():
    assert validate_signature_block([{"role": "客户项目负责人", "name": "张三"}]) is False


def test_signature_empty_role_fails():
    assert validate_signature_block([{"role": ""}]) is False
    assert validate_signature_block([]) is False


def test_reference_feedback_boundary_090():
    ref = evaluate_reference({**GO_EVIDENCE, "feedback_closure_rate": 0.90})
    assert by_id(ref, "R1")["passed"] is True
    ref = evaluate_reference({**GO_EVIDENCE, "feedback_closure_rate": 0.89})
    assert by_id(ref, "R1")["passed"] is False


def test_reference_training_boundary_095():
    ref = evaluate_reference({**GO_EVIDENCE, "training_coverage": 0.95})
    assert by_id(ref, "R2")["passed"] is True
    ref = evaluate_reference({**GO_EVIDENCE, "training_coverage": 0.94})
    assert by_id(ref, "R2")["passed"] is False


def test_reference_seed_rate_recorded_not_gating():
    ref = evaluate_reference({**GO_EVIDENCE, "seed_weekly_active_rate": 0.10})
    assert by_id(ref, "R3")["passed"] is None
    assert by_id(ref, "R3")["actual"] == 0.10
    assert decide({**GO_EVIDENCE, "seed_weekly_active_rate": 0.10})["conclusion"] == "Go"


def test_material_pack_has_6_items_and_timing():
    assert len(MATERIAL_PACK) == 6
    for item in MATERIAL_PACK:
        assert "会前 2 个工作日" in item["timing"]


def test_agenda_covers_pre_meeting_review_post():
    names = [a["name"] for a in AGENDA]
    assert "逐项过检查表" in names
    assert "结论三选一" in names
    assert "会后纪要" in names


def test_minutes_template_requires_role_confirmation():
    assert MINUTES_TEMPLATE["confirmation"] == "纪要由客户项目负责人角色确认"
    assert MINUTES_TEMPLATE["timing"] == "会后 1 个工作日内发出"
    assert "签字栏（只写角色）" in MINUTES_TEMPLATE["fields"]
