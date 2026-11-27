"""虚构测试数据：只用于样品与测试，不含任何真实个人信息或企业信息。"""

GO_EVIDENCE = {
    "open_p0": 0,
    "open_p1": 1,
    "p1_without_workaround": 0,
    "availability_7d": 0.997,
    "smoke_passed": 48,
    "smoke_total": 48,
    "backup_restore_success": True,
    "rollback_minutes": 12,
    "migration_diff_count": 0,
    "migration_diff_explained": 0,
    "security_high_vulns": 0,
    "feedback_closure_rate": 0.93,
    "training_coverage": 0.97,
    "seed_weekly_active_rate": 0.62,
}

CONDITIONAL_GO_EVIDENCE = {
    "open_p0": 0,
    "open_p1": 2,
    "p1_without_workaround": 0,
    "availability_7d": 0.996,
    "smoke_passed": 48,
    "smoke_total": 48,
    "backup_restore_success": True,
    "rollback_minutes": 14,
    "migration_diff_count": 2,
    "migration_diff_explained": 2,
    "security_high_vulns": 0,
    "feedback_closure_rate": 0.88,
    "training_coverage": 0.93,
    "seed_weekly_active_rate": 0.58,
}

NO_GO_EVIDENCE = {
    "open_p0": 0,
    "open_p1": 3,
    "p1_without_workaround": 1,
    "availability_7d": 0.992,
    "smoke_passed": 45,
    "smoke_total": 48,
    "backup_restore_success": True,
    "rollback_minutes": 18,
    "migration_diff_count": 3,
    "migration_diff_explained": 1,
    "security_high_vulns": 1,
    "feedback_closure_rate": 0.85,
    "training_coverage": 0.90,
    "seed_weekly_active_rate": 0.51,
}

CONDITIONAL_GO_EXAMPLE = {
    "conclusion": "有条件 Go",
    "evidence": CONDITIONAL_GO_EVIDENCE,
    "conditions": [
        {
            "ref_id": "R1",
            "description": "反馈关闭率从 0.88 提升到 0.90 以上，关闭剩余反馈并复核",
            "deadline": "2026-12-15",
        },
        {
            "ref_id": "R2",
            "description": "员工培训覆盖率从 0.93 提升到 0.95 以上，补训未覆盖员工并登记签到",
            "deadline": "2026-12-18",
        },
    ],
}

SIGNATURE_ROLES = [
    {"role": "客户项目负责人"},
    {"role": "核心团队负责人"},
    {"role": "测试负责人"},
    {"role": "运维负责人"},
]
