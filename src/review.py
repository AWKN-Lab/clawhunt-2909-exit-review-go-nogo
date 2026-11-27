"""试运行退出评审：Go / No-Go 判定（S4-GO-008 样品）。

只用虚构测试数据。判定规则全部取自平台问题描述原文：

硬性条件（全部满足才可 Go）：
  H1 无未关闭 P0
  H2 未关闭 P1 不超过 2 个且都有绕行方案
  H3 连续 7 天系统可用率 >= 99.5%
  H4 核心链路冒烟用例 100% 通过
  H5 最近一次备份恢复演练成功
  H6 最近一次回滚演练在 15 分钟内完成
  H7 迁移数据核对差异为 0 或差异已逐条解释
  H8 安全扫描无高危漏洞

参考条件（不单独否决 Go，但低于阈值时进入有条件 Go）：
  R1 反馈关闭率 >= 90%
  R2 员工培训覆盖率 >= 95%
  R3 种子会员周活跃率：平台原文未给阈值，只记录数值，不参与判定。

结论：
  Go：8 条硬性全过，且参考条件无短板。
  有条件 Go：8 条硬性全过，但参考条件有短板；每项短板对应 1 个条件，
    每个条件必须有截止时间，到期前复核证据。
  No-Go：任一硬性条件不满足；每项不满足的硬性条件对应 1 项补救项，
    并约定再评审日期。
"""

from __future__ import annotations

HARD_CONDITIONS = [
    {
        "id": "H1",
        "name": "无未关闭 P0",
        "threshold": "未关闭 P0 = 0",
        "evidence_source": "缺陷清单（P0 未关闭数）",
    },
    {
        "id": "H2",
        "name": "未关闭 P1 不超过 2 个且都有绕行方案",
        "threshold": "未关闭 P1 <= 2 且无绕行方案的 P1 = 0",
        "evidence_source": "缺陷清单（P1 未关闭数与绕行方案）",
    },
    {
        "id": "H3",
        "name": "连续 7 天系统可用率 >= 99.5%",
        "threshold": "连续 7 天可用率 >= 0.995",
        "evidence_source": "监控报表（连续 7 天可用率）",
    },
    {
        "id": "H4",
        "name": "核心链路冒烟用例 100% 通过",
        "threshold": "冒烟通过数 = 用例总数，且总数 > 0",
        "evidence_source": "冒烟测试报告（通过数 / 总数）",
    },
    {
        "id": "H5",
        "name": "最近一次备份恢复演练成功",
        "threshold": "最近一次备份恢复演练结果 = 成功",
        "evidence_source": "备份恢复演练记录",
    },
    {
        "id": "H6",
        "name": "最近一次回滚演练在 15 分钟内完成",
        "threshold": "回滚演练耗时 <= 15 分钟",
        "evidence_source": "回滚演练记录（耗时分钟）",
    },
    {
        "id": "H7",
        "name": "迁移数据核对差异为 0 或差异已逐条解释",
        "threshold": "差异数 = 0，或未解释差异数 = 0",
        "evidence_source": "迁移数据核对报告（差异数与逐条解释）",
    },
    {
        "id": "H8",
        "name": "安全扫描无高危漏洞",
        "threshold": "高危漏洞数 = 0",
        "evidence_source": "安全扫描报告（高危漏洞数）",
    },
]

REFERENCE_CONDITIONS = [
    {
        "id": "R1",
        "name": "反馈关闭率 >= 90%",
        "threshold": "反馈关闭率 >= 0.90",
        "evidence_source": "反馈清单（关闭率）",
    },
    {
        "id": "R2",
        "name": "员工培训覆盖率 >= 95%",
        "threshold": "员工培训覆盖率 >= 0.95",
        "evidence_source": "培训签到记录（覆盖率）",
    },
    {
        "id": "R3",
        "name": "种子会员周活跃率",
        "threshold": "平台原文未给阈值，只记录数值，不参与判定",
        "evidence_source": "会员活跃报表（周活跃率）",
    },
]

CONCLUSIONS = ("Go", "有条件 Go", "No-Go")


def evaluate_hard(evidence: dict) -> list[dict]:
    """逐条判定 8 条硬性条件，返回每条的通过情况与实际值。"""
    p1_without_workaround = evidence.get("p1_without_workaround", 0)
    migration_unexplained = evidence.get("migration_diff_count", 0) - evidence.get(
        "migration_diff_explained", 0
    )
    checks = [
        ("H1", evidence.get("open_p0", 0) == 0, evidence.get("open_p0")),
        (
            "H2",
            evidence.get("open_p1", 0) <= 2 and p1_without_workaround == 0,
            (evidence.get("open_p1"), p1_without_workaround),
        ),
        ("H3", evidence.get("availability_7d", 0) >= 0.995, evidence.get("availability_7d")),
        (
            "H4",
            evidence.get("smoke_total", 0) > 0
            and evidence.get("smoke_passed", 0) == evidence.get("smoke_total", 0),
            (evidence.get("smoke_passed"), evidence.get("smoke_total")),
        ),
        ("H5", evidence.get("backup_restore_success", False) is True, evidence.get("backup_restore_success")),
        ("H6", evidence.get("rollback_minutes", 9999) <= 15, evidence.get("rollback_minutes")),
        ("H7", migration_unexplained == 0, (evidence.get("migration_diff_count"), evidence.get("migration_diff_explained"))),
        ("H8", evidence.get("security_high_vulns", 0) == 0, evidence.get("security_high_vulns")),
    ]
    out = []
    for cond_id, passed, actual in checks:
        cond = next(c for c in HARD_CONDITIONS if c["id"] == cond_id)
        out.append(
            {
                "id": cond_id,
                "name": cond["name"],
                "threshold": cond["threshold"],
                "evidence_source": cond["evidence_source"],
                "passed": bool(passed),
                "actual": actual,
            }
        )
    return out


def evaluate_reference(evidence: dict) -> list[dict]:
    """判定参考条件。R3 只记录，不参与通过与否的判定。"""
    return [
        {
            "id": "R1",
            "name": "反馈关闭率 >= 90%",
            "threshold": "反馈关闭率 >= 0.90",
            "evidence_source": "反馈清单（关闭率）",
            "passed": evidence.get("feedback_closure_rate", 0) >= 0.90,
            "actual": evidence.get("feedback_closure_rate"),
        },
        {
            "id": "R2",
            "name": "员工培训覆盖率 >= 95%",
            "threshold": "员工培训覆盖率 >= 0.95",
            "evidence_source": "培训签到记录（覆盖率）",
            "passed": evidence.get("training_coverage", 0) >= 0.95,
            "actual": evidence.get("training_coverage"),
        },
        {
            "id": "R3",
            "name": "种子会员周活跃率",
            "threshold": "平台原文未给阈值，只记录数值，不参与判定",
            "evidence_source": "会员活跃报表（周活跃率）",
            "passed": None,
            "actual": evidence.get("seed_weekly_active_rate"),
        },
    ]


def decide(evidence: dict, condition_deadlines: dict | None = None) -> dict:
    """给出结论。

    condition_deadlines：有条件 Go 时必填，键为参考条件 id（R1/R2），
    值为截止时间字符串；缺失时抛 ValueError，防无截止时间的条件放行。
    """
    hard = evaluate_hard(evidence)
    ref = evaluate_reference(evidence)
    failed_hard = [r for r in hard if not r["passed"]]
    shortfalls = [r for r in ref if r["passed"] is False]
    if failed_hard:
        return {
            "conclusion": "No-Go",
            "hard": hard,
            "reference": ref,
            "conditions": [],
            "remediations": [
                {"hard_id": r["id"], "name": r["name"], "action": "整改后重新取证"}
                for r in failed_hard
            ],
            "re_review_date_required": True,
        }
    if shortfalls:
        deadlines = condition_deadlines or {}
        missing = [r["id"] for r in shortfalls if not deadlines.get(r["id"])]
        if missing:
            raise ValueError("有条件 Go 缺少截止时间：%s" % ",".join(missing))
        return {
            "conclusion": "有条件 Go",
            "hard": hard,
            "reference": ref,
            "conditions": [
                {
                    "ref_id": r["id"],
                    "name": r["name"],
                    "actual": r["actual"],
                    "threshold": r["threshold"],
                    "deadline": deadlines[r["id"]],
                }
                for r in shortfalls
            ],
            "remediations": [],
            "re_review_date_required": False,
        }
    return {
        "conclusion": "Go",
        "hard": hard,
        "reference": ref,
        "conditions": [],
        "remediations": [],
        "re_review_date_required": False,
    }


def follow_up_template(conclusion: str) -> dict:
    """每种结论对应的后续动作模板。"""
    templates = {
        "Go": {
            "conclusion": "Go",
            "next_actions": [
                "正式上线，按上线清单执行",
                "会后 1 个工作日内发纪要并由客户项目负责人角色确认",
            ],
            "deadline_required": False,
            "re_review_date_required": False,
        },
        "有条件 Go": {
            "conclusion": "有条件 Go",
            "next_actions": [
                "按条件逐项整改，到期前复核证据",
                "条件到期未达标则改判 No-Go 并约定再评审日期",
                "会后 1 个工作日内发纪要并由客户项目负责人角色确认",
            ],
            "deadline_required": True,
            "re_review_date_required": False,
        },
        "No-Go": {
            "conclusion": "No-Go",
            "next_actions": [
                "按补救项逐项整改，补救项逐项重新取证",
                "约定再评审日期",
                "会后 1 个工作日内发纪要并由客户项目负责人角色确认",
            ],
            "deadline_required": False,
            "re_review_date_required": True,
        },
    }
    if conclusion not in templates:
        raise ValueError("未知结论：%s" % conclusion)
    return templates[conclusion]


def validate_signature_block(signatures: list[dict]) -> bool:
    """签字栏只写角色，不出现真实人名。

    signatures 每项只应有 role；出现非空 name 即不合格；role 为空也不合格。
    """
    if not signatures:
        return False
    for sig in signatures:
        if not sig.get("role"):
            return False
        if sig.get("name"):
            return False
    return True


def validate_example_conditional_go(example: dict) -> bool:
    """校验示例：必须是「有条件 Go」，恰好 2 个条件，每个条件有截止时间，
    且 8 条硬性条件全过。"""
    if example.get("conclusion") != "有条件 Go":
        return False
    conditions = example.get("conditions", [])
    if len(conditions) != 2:
        return False
    for cond in conditions:
        if not cond.get("description") or not cond.get("deadline"):
            return False
    hard = evaluate_hard(example.get("evidence", {}))
    return all(r["passed"] for r in hard)
