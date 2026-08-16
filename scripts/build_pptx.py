#!/usr/bin/env python3
"""Build the 12-slide GOAI prelim PPT. One idea per slide."""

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
GOOD = RGBColor(0x3D, 0xD6, 0x8C)
BAD = RGBColor(0xFF, 0x6B, 0x6B)


def _bg(slide, prs):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG
    # python-pptx may ignore slide bg on some themes; add a full rect.
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Emu(0), Emu(0), prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = BG
    shape.line.fill.background()
    # send to back
    sp_tree = slide.shapes._spTree
    sp = shape._element
    sp_tree.remove(sp)
    sp_tree.insert(2, sp)


def _box(slide, l, t, w, h, text, size=20, color=INK, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.name = "Calibri"
    return box


def add_slide(prs, kicker, title, body, footer="Pruva · GOAI Agent Infra"):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, prs)
    _box(slide, 0.7, 0.28, 12, 0.35, kicker, 14, ACC, True)
    _box(slide, 0.7, 0.6, 12, 1.1, title, 32, INK, True)
    _box(slide, 0.7, 1.9, 12, 4.6, body, 20, MUTED)
    _box(slide, 0.7, 6.85, 12, 0.3, footer, 12, MUTED)
    return slide


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    add_slide(
        prs,
        "PROJECT",
        "Pruva\nThe settlement layer for AI agents.",
        "Today, agents can act, but they cannot reliably settle.\n"
        "We build Pruva. It gives agents a verdict they can prove.",
    )
    add_slide(
        prs,
        "THE PROBLEM",
        "Unsettled claims enter production.",
        "1. Conflict resolved by tone\n"
        "2. Tool failure still marked done\n"
        "3. High-risk action without a receipt\n\n"
        "2030 test: more agents → this gets worse. That is infrastructure.",
    )
    add_slide(
        prs,
        "WHY CURRENT AGENTS FAIL",
        "Chat, traces, and memory are not settlement.",
        "Multi-agent chat → a longer transcript\n"
        "Observability → calls, not verdicts\n"
        "Memory → more unmarked “facts”\n"
        "Skills-as-prompts → one-off scripts\n\n"
        "Missing primitive: Settlement.",
    )
    add_slide(
        prs,
        "INFRASTRUCTURE PRIMITIVE",
        "A claim is not a fact until it is settled.",
        "Claim + Evidence + Admissibility floor\n"
        "        → Verification Pyramid\n"
        "        → Verdict\n"
        "        → Decision / Action / Rollback\n\n"
        "Analogous to a commit — for agent statements.",
    )
    add_slide(
        prs,
        "ARCHITECTURE",
        "Two planes: collaboration + settlement.",
        "AgentTeams: Manager · Leader · Workers · Human · Rooms · MinIO\n"
        "Pruva: Coordinator · Investigator · Executor · Verifier\n"
        "Skill Registry → Tool / MCP contract\n"
        "Shared State · Evidence Store · Policy · OTel-shaped traces",
    )
    add_slide(
        prs,
        "AGENTTEAMS",
        "Mapped, not name-dropped.",
        "Coordinator = Manager (not in Team Room)\n"
        "Investigator / Executor / Verifier = Workers\n"
        "Human L2 = R3+ approval\n"
        "MinIO = evidence blobs\n"
        "Room message = projection of a typed payload\n"
        "{sender, claims[], evidence[], risk, confidence}",
    )
    add_slide(
        prs,
        "SKILL ENGINEERING",
        "Skills are the reusable capability layer.",
        "discover → authz → schema → invoke → validate → trace\n\n"
        "Same skills across ops / release / claims:\n"
        "collect_evidence · cross_source_verify · issue_verdict\n"
        "check_policy · create_rollback_plan\n\n"
        "Swap the skill pack, not the runtime.",
    )
    add_slide(
        prs,
        "CONTEXT + VERIFY + OBSERVE",
        "Three official context types. LLM last.",
        "Shared State + Trace + Memory  (RAG later)\n\n"
        "Pyramid:\n"
        "Deterministic → External state → Cross-source\n"
        "→ LLM-as-judge only if needed → Human\n\n"
        "Unmarked memory is unverified, never a fact.",
    )
    add_slide(
        prs,
        "FAILURE / APPROVAL / ROLLBACK",
        "The demo is the red path.",
        "R0 auto · R1 audit · R2 rollback required · R3 human · R4 multi-party\n\n"
        "Plants: timeout · conflicting evidence · rejected claim · R3 block\n"
        "Recovery: detect → replan → alternate path → settle",
    )
    add_slide(
        prs,
        "DEMO",
        "Incident in, receipt out.",
        "Pool collapse → task graph → claims\n"
        "Conflict opens · stale ticket rejected · config change settled\n"
        "R2 revert executes with before/after + rollback\n"
        "R3 index waits for a human\n"
        "Timeline shows evidence ids, not a chat dump",
    )
    add_slide(
        prs,
        "LANDSCAPE",
        "Honest novelty: emerging + novel combination.",
        "AgentTeams = who talks\n"
        "LangSmith = what was called\n"
        "Temporal = durable code\n"
        "RAILS / PoE = papers & commerce protocols\n\n"
        "Pruva = whether a claim may become a decision.\n"
        "We do not claim “world first.”",
    )
    add_slide(
        prs,
        "OPEN SOURCE + ROADMAP",
        "Apache-2.0. Adapters later, core now.",
        "Now: local MVP + schemas + skill contract + incident pack\n"
        "Semi-final: AgentTeams YAML apply + Element + MinIO\n"
        "Later: Higress MCP · Nacos skills · AgentLoop export\n\n"
        "Cloud products are not the score function.",
    )
    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
