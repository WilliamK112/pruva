#!/usr/bin/env python3
"""Build the 12-slide GOAI prelim PPT. Chinese primary, English one-liner."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

OUT = Path(__file__).resolve().parents[1] / "submission" / "Pruva_GOAI_AgentInfra.pptx"
INK = RGBColor(0xE8, 0xEE, 0xF4)
MUTED = RGBColor(0x8A, 0xA0, 0xB5)
ACC = RGBColor(0x6C, 0xB6, 0xFF)
BG = RGBColor(0x0C, 0x11, 0x16)
CN = "PingFang SC"
EN = "Calibri"


def _bg(slide, prs):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Emu(0), Emu(0), prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = BG
    shape.line.fill.background()
    sp_tree = slide.shapes._spTree
    sp = shape._element
    sp_tree.remove(sp)
    sp_tree.insert(2, sp)


def _box(slide, l, t, w, h, text, size=20, color=INK, bold=False, font=CN):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.name = font
    return box


def add_slide(prs, kicker, title, en_line, body):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, prs)
    _box(slide, 0.7, 0.22, 12, 0.32, kicker, 13, ACC, True)
    _box(slide, 0.7, 0.52, 12, 1.05, title, 30, INK, True)
    _box(slide, 0.7, 1.55, 12, 0.38, en_line, 15, MUTED, False, EN)
    _box(slide, 0.7, 2.05, 12, 4.4, body, 18, MUTED)
    _box(slide, 0.7, 6.88, 12, 0.28, "Pruva · 新智基座 Agent Infra · GOAI 2026", 12, MUTED)
    return slide


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    add_slide(
        prs,
        "项目  PROJECT",
        "Pruva\nAgent 主张结算层",
        "The settlement layer for AI agents.",
        "今天，Agent 已经能行动，却不能被可靠结算。\n"
        "我们做 Pruva，让每条主张先得到可证明的裁决。\n\n"
        "Today, agents can act, but they cannot reliably settle.",
    )
    add_slide(
        prs,
        "痛点  THE PROBLEM",
        "未结算主张正在进入生产",
        "Unsettled claims enter production.",
        "1. 冲突凭语气解决\n"
        "2. 工具失败后任务仍显示完成\n"
        "3. 高风险动作没有收据\n\n"
        "Agent 越多，这个问题越严重。这是基础设施，不是聊天机器人。",
    )
    add_slide(
        prs,
        "现状为什么不够  WHY CURRENT AGENTS FAIL",
        "聊天、轨迹、记忆都不是结算",
        "Chat, traces, and memory are not settlement.",
        "多 Agent 对话 → 更长的聊天记录\n"
        "可观测 → 证明调用过，不证明主张成立\n"
        "记忆 → 更多未标记的「事实」\n"
        "飞书 aily → 在办公套件里把活干完\n\n"
        "缺的原语：结算 Settlement",
    )
    add_slide(
        prs,
        "基础设施原语  PRIMITIVE",
        "主张在结算前不是事实",
        "A claim is not a fact until it is settled.",
        "主张 + 证据 + 可采信门槛\n"
        "        → 验证金字塔\n"
        "        → 裁决\n"
        "        → 决策 / 动作 / 回滚\n\n"
        "像数据库的提交，但是针对 Agent 的一句话。",
    )
    add_slide(
        prs,
        "架构  ARCHITECTURE",
        "两个平面：协作 + 结算",
        "Two planes: collaboration + settlement.",
        "AgentTeams：Manager · Leader · Worker · 人 · 房间\n"
        "Pruva：协调器 · 调查员 · 执行器 · 验证器\n"
        "Skill 注册表 → 工具 / MCP 契约\n"
        "共享状态 · 证据库 · 策略 · 轨迹",
    )
    add_slide(
        prs,
        "AGENTTEAMS 映射",
        "是映射，不是点名",
        "Mapped, not name-dropped.",
        "协调器 = Manager（不进 Team 房间）\n"
        "调查员 / 执行器 / 验证器 = Worker\n"
        "人 L2 = R3 以上审批\n"
        "房间消息 = 结构化对象的投影\n"
        "发送方、主张、证据、风险、置信度",
    )
    add_slide(
        prs,
        "SKILL 工程",
        "Skill 是可复用能力层",
        "Skills are the reusable capability layer.",
        "发现 → 鉴权 → 校验 → 调用 → 验证输出 → 记轨迹\n\n"
        "跨运维 / 发版 / 理赔复用：\n"
        "取证 · 跨源对证 · 出裁决 · 策略门禁 · 回滚计划\n\n"
        "换 Skill 包，不换运行时。",
    )
    add_slide(
        prs,
        "上下文 · 验证 · 观测",
        "官方三类上下文。模型放最后。",
        "Shared state + trace + memory. LLM last.",
        "共享状态 + 轨迹 + 记忆（检索稍后）\n\n"
        "金字塔：\n"
        "确定性 → 外部状态 → 跨源对证\n"
        "→ 必要时才用模型 → 人\n\n"
        "未标记记忆永远不是事实。",
    )
    add_slide(
        prs,
        "失败 / 审批 / 回滚",
        "Demo 走红灯，不走绿灯",
        "The demo is the red path.",
        "R0 自动 · R1 审计 · R2 必须回滚 · R3 必须人批 · R4 多方\n\n"
        "预埋：超时 · 证据冲突 · 主张驳回 · R3 阻断\n"
        "恢复：发现 → 重规划 → 换路 → 结算",
    )
    add_slide(
        prs,
        "演示  DEMO",
        "事故进来，收据出去",
        "Incident in, receipt out.",
        "连接池打满 → 任务图 → 主张\n"
        "冲突立案 · 过期工单被驳回 · 配置变更被结算\n"
        "R2 回滚带前后状态执行\n"
        "R3 建索引等人批准\n"
        "时间线展示证据编号，不是聊天记录",
    )
    add_slide(
        prs,
        "和飞书的区别  VS FEISHU",
        "飞书是协作执行，Pruva 是放行合同",
        "Feishu executes in an office suite. Pruva settles claims.",
        "飞书 aily = 在飞书里当 AI 同事、交文档\n"
        "AgentTeams = 谁和谁协作\n"
        "LangSmith = 调用过什么\n"
        "Pruva = 这句话能不能成为企业决策\n\n"
        "不是全球首创，是新兴问题 + 新组合。\n"
        "不是反飞书：飞书可以当前端。",
    )
    add_slide(
        prs,
        "开源与路线  OPEN SOURCE",
        "Apache-2.0。先核心，后适配。",
        "Adapters later. Core now.",
        "现在：本地 MVP · 契约 · 事故 Skill 包\n"
        "复赛：AgentTeams 正式部署 · 房间 · 对象存储\n"
        "之后：Higress MCP · Nacos Skill · AgentLoop\n\n"
        "不靠堆云产品得分。",
    )
    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
