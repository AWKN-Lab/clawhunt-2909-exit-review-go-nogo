"""评审材料模板：检查表、材料包清单、议程、结论记录与纪要模板。"""

CHECKLIST = [
    {"section": "硬性条件", "items": "H1-H8，见 src/review.py HARD_CONDITIONS"},
    {"section": "参考条件", "items": "R1-R3，见 src/review.py REFERENCE_CONDITIONS"},
]

MATERIAL_PACK = [
    {"item": "退出评审检查表", "timing": "会前 2 个工作日随材料包发出"},
    {"item": "8 条硬性条件的证据链接（每条 1 份）", "timing": "会前 2 个工作日随材料包发出"},
    {"item": "参考条件数据（反馈关闭率、培训覆盖率、种子会员周活跃率）", "timing": "会前 2 个工作日随材料包发出"},
    {"item": "评审会议程", "timing": "会前 2 个工作日随材料包发出"},
    {"item": "结论记录模板与签字栏（只写角色）", "timing": "会前 2 个工作日随材料包发出"},
    {"item": "用虚构数据填写的示例（有条件 Go）", "timing": "会前 2 个工作日随材料包发出"},
]

AGENDA = [
    {"step": 1, "name": "开场与材料包确认", "content": "确认材料包已于会前 2 个工作日发出，参会角色到齐"},
    {"step": 2, "name": "逐项过检查表", "content": "H1-H8 每项出示证据链接，逐项判定通过或不通过"},
    {"step": 3, "name": "参考条件复核", "content": "R1-R3 逐项核对数值，记录短板"},
    {"step": 4, "name": "结论三选一", "content": "Go / 有条件 Go / No-Go 三选一，写清条件或补救项"},
    {"step": 5, "name": "签字确认", "content": "签字栏只写角色，不出现真实人名"},
    {"step": 6, "name": "会后纪要", "content": "会后 1 个工作日内发纪要并由客户项目负责人角色确认"},
]

MINUTES_TEMPLATE = {
    "fields": ["评审日期", "结论（Go / 有条件 Go / No-Go）", "条件与截止时间", "补救项与再评审日期", "签字栏（只写角色）"],
    "confirmation": "纪要由客户项目负责人角色确认",
    "timing": "会后 1 个工作日内发出",
}
