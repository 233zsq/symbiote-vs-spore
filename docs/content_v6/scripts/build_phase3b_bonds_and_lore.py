"""Phase 3b Builder: Deterministically structure NPC bond arcs and 10 Remnant Archives from v6 master markdown."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BONDS_MD = ROOT / "docs" / "NPC人物弧光与羁绊支线_v6.md"
LORE_MD = ROOT / "docs" / "残界文献与碎片档案_v6.md"
NPC_OUT = ROOT / "docs" / "content_v6" / "data" / "npcs" / "npc_bond_arcs_v6.json"
LORE_OUT = ROOT / "docs" / "content_v6" / "data" / "lore" / "remnant_archives_v6.json"
NPC_OUT.parent.mkdir(parents=True, exist_ok=True)
LORE_OUT.parent.mkdir(parents=True, exist_ok=True)


def strip_md_italics(text: str) -> str:
    text = text.strip()
    if text.startswith("*") and text.endswith("*") and len(text) >= 2:
        text = text[1:-1].strip()
    return re.sub(r"^((?:&.)*)“(.+)”((?:&.)*)$", r"\1\2\3", text)


def parse_act_block(act_id: str, title: str, trigger_text: str, body: str, default_speaker: str, trigger_quest: str | None) -> dict:
    # Extract quoted blocks and/or choice items cleanly
    lines_out: list[dict] = []
    # Split off choices section if present
    parts = re.split(r"^\*\*【玩家选项】\*\*\s*$", body, maxsplit=1, flags=re.M)
    pre = parts[0]
    post = parts[1] if len(parts) > 1 else ""

    # Parse speaker headers and blockquotes in `pre`
    current_speaker = default_speaker
    current_lines: list[str] = []
    for raw_line in pre.splitlines():
        s = raw_line.strip()
        m_sp = re.match(r"^\*\*【([^】]+)】\*\*(?:\s*\*([^*]+)\*)?\s*$", s)
        if m_sp:
            if current_lines:
                lines_out.append({"speaker": current_speaker, "text": "\n".join(current_lines)})
                current_lines = []
            current_speaker = m_sp.group(1)
            aside = (m_sp.group(2) or "").strip()
            if aside:
                current_lines.append(aside)
        elif s.startswith("> "):
            current_lines.append(s[2:].strip())
    if current_lines:
        lines_out.append({"speaker": current_speaker, "text": "\n".join(current_lines)})

    choices: list[dict] = []
    if post:
        cur_choice: dict | None = None
        for raw_line in post.splitlines():
            m_ch = re.match(r"^(\d+)\.\s*\*\*“(.+?)”\*\*\s*$", raw_line.strip())
            if m_ch:
                if cur_choice:
                    choices.append(cur_choice)
                cur_choice = {
                    "choice_id": f"{act_id}_choice_{m_ch.group(1)}",
                    "prompt": m_ch.group(2).strip(),
                    "replies": [],
                    "doc_unlock": None,
                }
                continue
            if cur_choice:
                m_ans = re.match(
                    r"^\s*-\s*(?:\*\*【([^】]+)】\*\*(?:\s*\*([^*]+)\*)?：)?\*(.+?)\*(?:\s*\*（解锁/推进 `([^`]+)`[^）]*）\*)?\s*$",
                    raw_line,
                )
                if m_ans:
                    sp = m_ans.group(1) or default_speaker
                    aside = (m_ans.group(2) or "").strip()
                    reply_txt = strip_md_italics(m_ans.group(3))
                    if aside:
                        reply_txt = f"{aside}\n{reply_txt}"
                    cur_choice["replies"].append({"speaker": sp, "text": reply_txt})
                    if m_ans.group(4):
                        cur_choice["doc_unlock"] = m_ans.group(4)
                else:
                    m_doc = re.search(r"`(DOC-\d+)`", raw_line)
                    if m_doc:
                        cur_choice["doc_unlock"] = m_doc.group(1)
        if cur_choice:
            choices.append(cur_choice)

    return {
        "act_id": act_id,
        "title": title,
        "trigger": trigger_text,
        "trigger_quest_id": trigger_quest,
        "lines": lines_out,
        "choices": choices,
    }


def parse_bonds(raw: str) -> dict:
    sec_headers = list(re.finditer(r"^## ([一二三四五])、(.+)$", raw, re.M))
    arcs_meta = [
        ("bond_shenmo", "npc_shenmo", "司灯人·沈默", ["v6:main/stage_1/e6_v4_m01", "v6:main/stage_2/e6_v4_m08", "v6:main/finale/e6_lb_notch_victory"]),
        ("bond_hongtie", "npc_hongtie", "红铁", ["v6:main/stage_1/e6_v4_m02", "v6:main/stage_4/e6_v4_m18", "v6:main/stage_4/e6_lb_entity_303_victory"]),
        ("bond_compass0", "npc_compass0", "零号罗盘", ["v6:main/stage_2/e6_v4_m08", "v6:main/stage_4/e6_lb_null_victory", "v6:main/finale/e6_lb_notch_victory"]),
        ("bond_faceless_scribe", "npc_faceless_scribe", "无面抄录者", ["v6:main/stage_4/e6_lb_null_victory", "v6:main/finale/e6_v4_m26"]),
        ("bond_symbiote", "npc_symbiote", "异物", ["v6:main/stage_3/e6_v4_m09", "v6:main/stage_4/e6_lb_null_victory", "v6:main/finale/e6_v4_m25"]),
    ]

    arcs = []
    for idx, m in enumerate(sec_headers):
        end = sec_headers[idx + 1].start() if idx + 1 < len(sec_headers) else len(raw)
        sec_text = raw[m.end():end]
        arc_id, npc_id, speaker, q_hooks = arcs_meta[idx]
        title = m.group(2).strip()

        profile = {}
        for key, pat in [
            ("surface_identity", r"^- \*\*表面身份\*\*：(.+)$"),
            ("hidden_truth", r"^- \*\*隐藏(?:身世|真相|执念)\*\*：(.+)$"),
            ("narrative_core", r"^- \*\*为何执着于[^*]+\*\*：(.+)$"),
            ("emotional_arc", r"^- \*\*情感弧光\*\*：(.+)$"),
            ("narrative_position", r"^> \*\*叙事地位\*\*：(.+)$"),
        ]:
            mm = re.search(pat, sec_text, re.M)
            if mm:
                profile[key] = mm.group(1).strip()

        if idx < 4:
            act_matches = list(re.finditer(r"^#### (第[一二三]幕) · ([^（\n]+)(?:（触发：([^）]+)）)?\s*$", sec_text, re.M))
            acts = []
            for ai, am in enumerate(act_matches):
                a_end = act_matches[ai + 1].start() if ai + 1 < len(act_matches) else len(sec_text)
                a_body = sec_text[am.end():a_end].strip()
                act_id = f"{arc_id}_act_{ai + 1}"
                t_quest = q_hooks[ai] if ai < len(q_hooks) else None
                acts.append(parse_act_block(act_id, f"{am.group(1)} · {am.group(2).strip()}", (am.group(3) or "").strip(), a_body, speaker, t_quest))
            arcs.append({
                "arc_id": arc_id,
                "npc_id": npc_id,
                "speaker": speaker,
                "title": title,
                "profile": profile,
                "quest_hooks": q_hooks,
                "acts": acts,
            })
        else:
            # Parse Symbiote 3 stage triggers + 3 climax rounds
            stage_triggers = []
            st_pat = re.compile(r"^- \*\*晋升【([^】]+)】\*\*[^：]*：\s*\n\s*`([^`]+)`(?:\n((?:\s+- \*选项 [AB].*\n?)*))?", re.M)
            for sm in st_pat.finditer(sec_text):
                st_name = sm.group(1).strip()
                st_key = st_name.split()[-1].lower()
                opts = []
                if sm.group(3):
                    for om in re.finditer(r"- \*选项 ([AB])（“(.+?)”）\* → `([^`]+)`", sm.group(3)):
                        opts.append({
                            "choice_id": f"sym_{st_key}_{om.group(1).lower()}",
                            "prompt": om.group(2).strip(),
                            "reply": om.group(3).strip(),
                        })
                stage_triggers.append({
                    "trigger_id": f"bond_symbiote_{st_key}",
                    "stage_label": st_name,
                    "text": sm.group(2).strip(),
                    "choices": opts,
                })

            round_matches = list(re.finditer(r"^#### (第[一二三]轮)：(.+)$", sec_text, re.M))
            climax_rounds = []
            for ri, rm in enumerate(round_matches):
                r_end = round_matches[ri + 1].start() if ri + 1 < len(round_matches) else len(sec_text)
                r_body = sec_text[rm.end():r_end]
                # Extract narrative italic lead line + named speakers + choices
                nar_lines = [lm.group(1).strip() for lm in re.finditer(r"^\*([^*]+)\*\s*$", r_body, re.M)]
                parsed = parse_act_block(f"bond_symbiote_climax_r{ri + 1}", f"{rm.group(1)}：{rm.group(2).strip()}", "击败 LB03 Null 后首次踏入 M25 腐败母巢出发线", r_body, "异物", "v6:main/finale/e6_v4_m25")
                if nar_lines:
                    parsed["narration"] = "\n".join(nar_lines)
                climax_rounds.append(parsed)

            arcs.append({
                "arc_id": arc_id,
                "npc_id": npc_id,
                "speaker": speaker,
                "title": title,
                "profile": profile,
                "quest_hooks": q_hooks,
                "stage_triggers": stage_triggers,
                "climax_event": {
                    "event_id": "bond_symbiote_hive_call",
                    "title": "高潮幕 · 《同类的呼唤》",
                    "trigger_quest_id": "v6:main/finale/e6_v4_m25",
                    "prerequisite_quest_id": "v6:main/stage_4/e6_lb_null_victory",
                    "rounds": climax_rounds,
                },
                "acts": climax_rounds,
            })

    return {
        "schema_version": "v6-1.0",
        "source": "docs/NPC人物弧光与羁绊支线_v6.md",
        "arc_count": len(arcs),
        "arcs": arcs,
    }


def parse_lore(raw: str) -> dict:
    # Overview table mapping for unlock_timing & foreshadowing
    overview = {}
    for mm in re.finditer(r"^\|\s*\*\*(DOC-\d\d)\*\*\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|", raw, re.M):
        overview[mm.group(1)] = {
            "table_title": mm.group(2).strip(),
            "unlock_timing": mm.group(3).strip(),
            "foreshadowing_role": mm.group(4).strip(),
        }

    quest_bindings = {
        "DOC-01": ("v6:main/stage_1/e6_v4_m03", "npc_compass0"),
        "DOC-02": ("v6:main/stage_2/e6_v4_m04", "npc_shenmo"),
        "DOC-03": ("v6:main/stage_2/e6_v4_m08", "npc_shenmo"),
        "DOC-04": ("v6:main/stage_2/e6_v4_m07", "npc_compass0"),
        "DOC-05": ("v6:main/stage_3/e6_v4_m12", "npc_shenmo"),
        "DOC-06": ("v6:main/stage_3/e6_v4_m16", "npc_faceless_scribe"),
        "DOC-07": ("v6:main/stage_4/e6_v4_m18", "npc_hongtie"),
        "DOC-08": ("v6:main/stage_4/e6_v4_m24", "npc_compass0"),
        "DOC-09": ("v6:main/stage_1/e6_v4_m01", "npc_shenmo"),
        "DOC-10": ("v6:main/finale/e6_lb_notch_victory", "npc_faceless_scribe"),
    }

    doc_headers = list(re.finditer(r"^## `(DOC-\d\d)`\s+(.+)$", raw, re.M))
    docs = []
    for idx, dm in enumerate(doc_headers):
        doc_id = dm.group(1)
        title = dm.group(2).strip()
        end = doc_headers[idx + 1].start() if idx + 1 < len(doc_headers) else len(raw)
        sec = raw[dm.end():end]

        m_attr = re.search(r"^> \*(.+)\*\s*$", sec, re.M)
        attribution = m_attr.group(1).strip() if m_attr else ""

        sub_matches = list(re.finditer(r"^### (.+)$", sec, re.M))
        pages = []
        if sub_matches:
            for si, sm in enumerate(sub_matches):
                s_end = sub_matches[si + 1].start() if si + 1 < len(sub_matches) else len(sec)
                s_body = sec[sm.end():s_end]
                m_blk = re.search(r"```text\s*\n(.*?)\n```", s_body, re.S)
                pages.append({
                    "page_index": si,
                    "heading": sm.group(1).strip(),
                    "content": m_blk.group(1).strip() if m_blk else "",
                })
        else:
            m_blk = re.search(r"```text\s*\n(.*?)\n```", sec, re.S)
            m_note = re.search(r"^\*（([^）]+)）\*\s*\n“(.+)”\s*$", sec, re.M)
            body = m_blk.group(1).strip() if m_blk else ""
            if m_note:
                body = body + f"\n\n&7&o（{m_note.group(1)}）&r\n“{m_note.group(2)}”"
            pages.append({
                "page_index": 0,
                "heading": title,
                "content": body,
            })

        ov = overview.get(doc_id, {})
        unlock_qid, cur_npc = quest_bindings[doc_id]
        docs.append({
            "doc_id": doc_id,
            "guide_id": f"svs:{doc_id.lower().replace('-', '_')}",
            "title": title,
            "attribution": attribution,
            "unlock_timing": ov.get("unlock_timing", ""),
            "unlock_quest_id": unlock_qid,
            "curator_npc": cur_npc,
            "foreshadowing_role": ov.get("foreshadowing_role", ""),
            "page_count": len(pages),
            "pages": pages,
        })

    return {
        "schema_version": "v6-1.0",
        "source": "docs/残界文献与碎片档案_v6.md",
        "document_count": len(docs),
        "documents": docs,
    }


def main() -> None:
    bonds_doc = parse_bonds(BONDS_MD.read_text(encoding="utf-8"))
    lore_doc = parse_lore(LORE_MD.read_text(encoding="utf-8"))
    NPC_OUT.write_text(json.dumps(bonds_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    LORE_OUT.write_text(json.dumps(lore_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    total_pages = sum(d["page_count"] for d in lore_doc["documents"])
    print(f"Built Phase 3b: bond_arcs={bonds_doc['arc_count']}, lore_docs={lore_doc['document_count']}, total_lore_pages={total_pages}")


if __name__ == "__main__":
    main()
