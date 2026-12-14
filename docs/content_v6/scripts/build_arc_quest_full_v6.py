"""Workstream 3 Compiler: Compile full v6 dialogues, quests, and guides into official Arc Quest 1.0.9 datapack JSON."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
V6 = ROOT / "docs" / "content_v6"
DATA = V6 / "data"
OUT_BASE = V6 / "arc_quest_v6" / "data" / "svs" / "arc_quest"

SPEAKER_NAMES = {
    "svs:npc_shenmo": "司灯人·沈默",
    "svs:npc_hongtie": "红铁",
    "svs:npc_compass0": "零号罗盘",
    "svs:npc_symbiote": "体内异物",
    "svs:npc_faceless_scribe": "无面抄录者",
    "svs:boss_entity303": "实体 303",
    "svs:boss_arterius": "亚尔特硫斯",
    "svs:boss_notch": "造界者·Notch",
    "svs:boss_hive": "腐败母巢",
}


def lit(val: str) -> dict:
    s = re.sub(r"&([0-9a-fk-or])", r"§\1", val.strip())
    if not s:
        s = "……"
    return {"mode": "literal", "value": s}


def parse_set_flags_to_actions(set_flags: dict) -> list[dict]:
    acts = []
    for k, v in (set_flags or {}).items():
        if k == "svs_tone":
            acts.append({"type": "set_variable", "key": "svs_tone", "value": 1 if v == "curious" else 2})
        elif k == "svs_sym_stance":
            acts.append({"type": "set_variable", "key": "svs_sym_stance", "value": 1 if v == "deal" else 2})
        elif isinstance(v, bool):
            if v:
                acts.append({"type": "set_flag", "flagName": k})
        elif isinstance(v, int):
            acts.append({"type": "set_variable", "key": k, "value": v})
        else:
            acts.append({"type": "set_flag", "flagName": f"{k}_{v}"})
    return acts


def compile_ir_tree(tree_id: str, start_ir_id: str, ir_by_id: dict[str, dict]) -> dict:
    # BFS collect all reachable IR nodes from start_ir_id
    queue = [start_ir_id]
    seen = []
    while queue:
        cur = queue.pop(0)
        if cur in seen or cur not in ir_by_id:
            continue
        seen.append(cur)
        for ch in ir_by_id[cur].get("choices", []):
            nxt = ch.get("next_node")
            if nxt:
                queue.append(nxt)

    # Expand multi-line text_lines inside each IR node into sequential DialogueNodeSpec
    nodes = []
    # Map from IR node id -> first expanded nodeId
    entry_node_id = {}
    for ir_id in seen:
        ir = ir_by_id[ir_id]
        lines = [l for l in ir.get("text_lines", []) if str(l).strip()] or ["……"]
        base_id = ir_id.lower().replace("-", "_")
        entry_node_id[ir_id] = base_id if len(lines) == 1 else f"{base_id}_0"

    flag_token = tree_id.split(":", 1)[1]
    for ir_id in seen:
        ir = ir_by_id[ir_id]
        lines = [l for l in ir.get("text_lines", []) if str(l).strip()] or ["……"]
        speaker = lit(SPEAKER_NAMES.get(ir["speaker_id"], ir["speaker_id"]))
        base_id = ir_id.lower().replace("-", "_")
        ir_choices = ir.get("choices", [])

        compiled_choices = []
        if ir_choices:
            for idx, ch in enumerate(ir_choices, 1):
                c_spec = {
                    "choiceId": ch.get("choice_id") or f"{base_id}_c{idx}",
                    "text": lit(ch.get("label") or "继续"),
                }
                nxt = ch.get("next_node")
                if nxt and nxt in entry_node_id:
                    c_spec["nextNodeId"] = entry_node_id[nxt]
                    acts = parse_set_flags_to_actions(ch.get("set_flags"))
                    if acts:
                        c_spec["actions"] = acts
                else:
                    acts = parse_set_flags_to_actions(ch.get("set_flags"))
                    acts.append({"type": "set_flag", "flagName": f"svs_{flag_token}"})
                    acts.append({"type": "close"})
                    c_spec["actions"] = acts
                compiled_choices.append(c_spec)
        else:
            compiled_choices.append({
                "choiceId": f"{base_id}_end",
                "text": lit("结束对话"),
                "actions": [
                    {"type": "set_flag", "flagName": f"svs_{flag_token}"},
                    {"type": "close"},
                ],
            })

        if len(lines) == 1:
            nodes.append({
                "nodeId": entry_node_id[ir_id],
                "speaker": speaker,
                "text": lit(lines[0]),
                "choices": compiled_choices,
            })
        else:
            for li, line in enumerate(lines):
                nid = f"{base_id}_{li}"
                if li < len(lines) - 1:
                    nodes.append({
                        "nodeId": nid,
                        "speaker": speaker,
                        "text": lit(line),
                        "choices": [{"choiceId": f"{nid}_next", "text": lit("继续"), "nextNodeId": f"{base_id}_{li + 1}"}],
                    })
                else:
                    nodes.append({
                        "nodeId": nid,
                        "speaker": speaker,
                        "text": lit(line),
                        "choices": compiled_choices,
                    })

    root_speaker = lit(SPEAKER_NAMES.get(ir_by_id[start_ir_id]["speaker_id"], "未名记录"))
    return {
        "id": tree_id,
        "defaultNpc": root_speaker,
        "startNodeId": entry_node_id[start_ir_id],
        "repeatable": True,
        "nodes": nodes,
    }


def compile_bond_arcs(bonds: dict) -> dict[str, dict]:
    out = {}
    for arc in bonds["arcs"]:
        arc_id = arc["arc_id"]
        default_sp = lit(arc["speaker"])
        if arc_id != "bond_symbiote":
            for act in arc["acts"]:
                tid = f"svs:{act['act_id']}"
                nodes = []
                # Chain act['lines'] into sequential nodes, attach choices to last line
                lines = act["lines"]
                for li, entry in enumerate(lines):
                    nid = f"line_{li}"
                    sp = lit(entry["speaker"])
                    is_last = li == len(lines) - 1
                    if not is_last:
                        choices = [{"choiceId": f"{nid}_next", "text": lit("继续"), "nextNodeId": f"line_{li + 1}"}]
                    else:
                        if act["choices"]:
                            choices = []
                            for ci, ch in enumerate(act["choices"], 1):
                                rep_nid = f"reply_{ci}"
                                choices.append({
                                    "choiceId": ch["choice_id"],
                                    "text": lit(ch["prompt"]),
                                    "nextNodeId": rep_nid,
                                })
                                rep_text = "\n".join(r["text"] for r in ch["replies"]) if ch["replies"] else "……"
                                rep_sp = lit(ch["replies"][0]["speaker"]) if ch["replies"] else default_sp
                                acts = [{"type": "set_flag", "flagName": f"svs_{act['act_id']}"}]
                                if ch.get("doc_unlock"):
                                    acts.append({"type": "set_flag", "flagName": f"svs_unlock_{ch['doc_unlock'].lower().replace('-', '_')}"})
                                acts.append({"type": "close"})
                                nodes.append({
                                    "nodeId": rep_nid,
                                    "speaker": rep_sp,
                                    "text": lit(rep_text),
                                    "choices": [{"choiceId": f"{rep_nid}_done", "text": lit("结束对话"), "actions": acts}],
                                })
                        else:
                            choices = [{
                                "choiceId": f"{nid}_done",
                                "text": lit("结束对话"),
                                "actions": [{"type": "set_flag", "flagName": f"svs_{act['act_id']}"}, {"type": "close"}],
                            }]
                    nodes.insert(li, {
                        "nodeId": nid,
                        "speaker": sp,
                        "text": lit(entry["text"]),
                        "choices": choices,
                    })
                out[tid] = {
                    "id": tid,
                    "defaultNpc": default_sp,
                    "startNodeId": "line_0",
                    "repeatable": True,
                    "nodes": nodes,
                }
        else:
            # 3 stage triggers
            for st in arc["stage_triggers"]:
                tid = f"svs:{st['trigger_id']}"
                nodes = []
                if st["choices"]:
                    choices = []
                    for ci, ch in enumerate(st["choices"], 1):
                        rep_nid = f"reply_{ci}"
                        choices.append({
                            "choiceId": ch["choice_id"],
                            "text": lit(ch["prompt"]),
                            "nextNodeId": rep_nid,
                        })
                        nodes.append({
                            "nodeId": rep_nid,
                            "speaker": default_sp,
                            "text": lit(ch["reply"]),
                            "choices": [{"choiceId": f"{rep_nid}_done", "text": lit("继续猎杀"), "actions": [{"type": "set_flag", "flagName": f"svs_{st['trigger_id']}"}, {"type": "close"}]}],
                        })
                    nodes.insert(0, {"nodeId": "main", "speaker": default_sp, "text": lit(st["text"]), "choices": choices})
                else:
                    nodes.append({
                        "nodeId": "main",
                        "speaker": default_sp,
                        "text": lit(st["text"]),
                        "choices": [{"choiceId": "ack", "text": lit("继续"), "actions": [{"type": "set_flag", "flagName": f"svs_{st['trigger_id']}"}, {"type": "close"}]}],
                    })
                out[tid] = {
                    "id": tid,
                    "defaultNpc": default_sp,
                    "startNodeId": "main",
                    "repeatable": True,
                    "nodes": nodes,
                }

            # 3-round climax tree: svs:bond_symbiote_hive_call
            rounds = arc["climax_event"]["rounds"]
            r1, r2, r3 = rounds[0], rounds[1], rounds[2]
            nodes = []
            # r1 narration + hive + symbiote -> r2 choice fork
            r1_seq = []
            if r1.get("narration"):
                r1_seq.append(("母巢共振", r1["narration"]))
            for li, item in enumerate(r1["lines"]):
                r1_seq.append((item["speaker"], item["text"]))
            for idx, (sp, txt) in enumerate(r1_seq):
                nxt = f"r1_{idx + 1}" if idx < len(r1_seq) - 1 else "r2_fork"
                nodes.append({
                    "nodeId": f"r1_{idx}",
                    "speaker": lit(sp),
                    "text": lit(txt),
                    "choices": [{"choiceId": f"r1_{idx}_next", "text": lit("继续"), "nextNodeId": nxt}],
                })
            r2_choices = []
            for ci, ch in enumerate(r2["choices"], 1):
                rep_nid = f"r2_reply_{ci}"
                r2_choices.append({"choiceId": ch["choice_id"], "text": lit(ch["prompt"]), "nextNodeId": rep_nid})
                nodes.append({
                    "nodeId": rep_nid,
                    "speaker": lit(ch["replies"][0]["speaker"]),
                    "text": lit(ch["replies"][0]["text"]),
                    "choices": [{"choiceId": f"{rep_nid}_next", "text": lit("继续"), "nextNodeId": "r3_final"}],
                })
            nodes.append({
                "nodeId": "r2_fork",
                "speaker": lit("体内异物"),
                "text": lit("喂……搭档……你听见它们说什么了吗？"),
                "choices": r2_choices,
            })
            r3_txt = ((r3.get("narration") + "\n") if r3.get("narration") else "") + "\n".join(x["text"] for x in r3["lines"])
            nodes.append({
                "nodeId": "r3_final",
                "speaker": lit("体内异物"),
                "text": lit(r3_txt),
                "choices": [{
                    "choiceId": "hive_reject_start",
                    "text": lit("架起炮塔、点燃劫火——开始 M25 总攻"),
                    "actions": [
                        {"type": "set_flag", "flagName": "svs_hive_rejected"},
                        {"type": "close"},
                    ],
                }],
            })
            out["svs:bond_symbiote_hive_call"] = {
                "id": "svs:bond_symbiote_hive_call",
                "defaultNpc": lit("体内异物"),
                "startNodeId": "r1_0",
                "repeatable": False,
                "nodes": nodes,
            }
    return out


def compile_bdlg_from_md(script_md: str) -> dict[str, dict]:
    headers = list(re.finditer(r"^#### `(BDLG-[A-Z0-9-]+)`\s+(.+)$", script_md, re.M))
    out = {}
    for idx, hm in enumerate(headers):
        bid = hm.group(1)
        end = headers[idx + 1].start() if idx + 1 < len(headers) else script_md.find("\n## 三、", hm.end())
        if end < 0:
            end = len(script_md)
        body = script_md[hm.end():end]
        tid = f"svs:{bid.lower().replace('-', '_')}"

        # Extract speaker snippets: lines with **【Speaker】**... or `quote` or italicized lines
        segments = []
        cur_sp = None
        cur_buf = []
        for raw_line in body.splitlines():
            s = raw_line.strip()
            if s.startswith("- **【玩家选项】**") or s.startswith("**【玩家选项】**"):
                break
            m_inline = re.search(r"\*\*【([^】]+)】\*\*(?:\s*\*([^*]+)\*)?：\s*(?:`([^`]+)`|\*([^*]+)\*)", s)
            if m_inline:
                if cur_buf and cur_sp:
                    segments.append((cur_sp, "\n".join(cur_buf)))
                    cur_buf = []
                sp = m_inline.group(1).split("（")[0]
                aside = (m_inline.group(2) or "").strip()
                txt = (m_inline.group(3) or m_inline.group(4) or "").strip()
                txt = re.sub(r"^((?:&.)*)“(.+)”((?:&.)*)$", r"\1\2\3", txt)
                if aside:
                    txt = f"{aside}\n{txt}"
                segments.append((sp, txt))
                cur_sp = None
                continue
            m_head = re.match(r"^(?:-\s*)?\*\*【([^】]+)】\*\*(?:\s*\*([^*]+)\*)?：?\s*$", s)
            if m_head:
                if cur_buf and cur_sp:
                    segments.append((cur_sp, "\n".join(cur_buf)))
                    cur_buf = []
                cur_sp = m_head.group(1).split("（")[0]
                if m_head.group(2):
                    cur_buf.append(m_head.group(2).strip())
                continue
            if s.startswith("> ") and cur_sp:
                cur_buf.append(s[2:].strip())
        if cur_buf and cur_sp:
            segments.append((cur_sp, "\n".join(cur_buf)))

        if not segments:
            segments.append(("零号罗盘", hm.group(2).strip()))

        nodes = []
        for si, (sp, txt) in enumerate(segments):
            nid = f"seg_{si}"
            if si < len(segments) - 1:
                choices = [{"choiceId": f"{nid}_next", "text": lit("继续"), "nextNodeId": f"seg_{si + 1}"}]
            else:
                choices = [{
                    "choiceId": f"{nid}_done",
                    "text": lit("继续征途"),
                    "actions": [{"type": "set_flag", "flagName": f"svs_{bid.lower().replace('-', '_')}"}, {"type": "close"}],
                }]
            nodes.append({
                "nodeId": nid,
                "speaker": lit(sp),
                "text": lit(txt),
                "choices": choices,
            })

        out[tid] = {
            "id": tid,
            "defaultNpc": lit(segments[0][0]),
            "startNodeId": "seg_0",
            "repeatable": True,
            "nodes": nodes,
        }
    return out


def compile_quests(compendium: dict, main_quests: dict, bounties: dict, lore_docs: dict) -> dict[str, dict]:
    by_v6_qid = {q["id"]: q for q in main_quests["quests"] + bounties["quests"]}
    arena_slots = {
        "M01": "svs:rhyza_site",
        "M03": "svs:duneshockler_site",
        "M08": "svs:cornelia_site",
        "M16": "svs:melkor_site",
        "M22": "svs:nightlord_site",
    }
    guides_by_qid: dict[str, list[str]] = {}
    for doc in lore_docs["documents"]:
        guides_by_qid.setdefault(doc["unlock_quest_id"], []).append(doc["guide_id"])

    out = {}
    for idx, boss in enumerate(compendium["bosses"], 1):
        role = boss["role"]
        if role not in ("main", "bounty"):
            continue
        slot = boss["slot"]
        slug = f"main_{slot.lower()}" if role == "main" else f"bounty_{slot.lower()}"
        qid = f"svs:{slug}"
        qmeta = by_v6_qid.get(boss["v6_quest_id"], {})
        cat = "arc_quest:archon" if role == "main" else "arc_quest:adventure"
        summary = qmeta.get("summary") or boss["combat_profile"]["combat_traits"]

        phase = {
            "phaseId": "hunt",
            "displayName": lit(f"{slot} · {boss['name_zh']}"),
            "description": lit(boss["acquisition_and_entry"]["locator_method"]),
            "autoAdvanceOnComplete": True,
            "objectives": [{
                "id": "ftb_sync",
                "type": "arc_quest:custom",
                "targetId": f"svs:ftb_{slot.lower()}",
                "displayText": lit(f"击败 {boss['name_zh']}"),
                "requiredCount": 1,
            }],
        }
        granted = guides_by_qid.get(boss["v6_quest_id"])
        if granted:
            phase["guidesToGrantOnComplete"] = granted
        if slot in arena_slots:
            phase["trackingMarks"] = [{
                "id": f"{slot.lower()}_site",
                "target": {"type": "custom", "resolverId": arena_slots[slot]},
                "markerType": "QUEST_OBJECTIVE",
                "refreshTicks": 40,
                "maxDistance": 30000,
            }]

        out[qid] = {
            "id": qid,
            "category": cat,
            "mode": "PROGRESSION",
            "sortOrder": idx,
            "displayName": lit(f"{slot} · {boss['name_zh']}"),
            "description": lit(summary),
            "repeatable": False,
            "abandonable": False,
            "canBeAutoTrack": True,
            "initialPhaseId": "hunt",
            "phases": [phase],
            "completionRewards": [],
        }
    return out


def compile_guides(lore_docs: dict, sys_md: str) -> dict[str, dict]:
    out = {}
    # 1. 10 Remnant Archives -> arc_quest:quest
    for idx, doc in enumerate(lore_docs["documents"], 1):
        gid = doc["guide_id"]
        pages = []
        for p in doc["pages"]:
            txt = f"&6{p['heading']}&r\n\n{p['content']}" if doc["page_count"] > 1 else p["content"]
            pages.append({
                "media": {"type": "none"},
                "description": lit(txt),
            })
        out[gid] = {
            "id": gid,
            "category": "arc_quest:quest",
            "title": lit(f"{doc['doc_id']} · {doc['title']}"),
            "summary": lit(doc["attribution"] or doc["foreshadowing_role"]),
            "sortOrder": idx,
            "hidden": False,
            "repeatablePopup": False,
            "showUnlockPopup": True,
            "pages": pages,
        }

    # 2. 8 Core System Guides -> arc_quest:basics
    sys_headers = list(re.finditer(r"^### (\d+)\.\s+(.+)$", sys_md, re.M))
    for si, sm in enumerate(sys_headers):
        end = sys_headers[si + 1].start() if si + 1 < len(sys_headers) else sys_md.find("\n## 四、", sm.end())
        if end < 0:
            end = len(sys_md)
        sec = sys_md[sm.end():end]
        m_blk = re.search(r"```text\s*\n(.*?)\n```", sec, re.S)
        body = m_blk.group(1).strip() if m_blk else sec.strip()
        num = int(sm.group(1))
        gid = f"svs:sys_{num:02d}"
        out[gid] = {
            "id": gid,
            "category": "arc_quest:basics",
            "title": lit(f"系统指南 {num:02d} · {sm.group(2).strip()}"),
            "summary": lit("SvS v6 核心机制与防踩坑玩家指南"),
            "sortOrder": 100 + num,
            "hidden": False,
            "repeatablePopup": False,
            "showUnlockPopup": False,
            "pages": [{
                "media": {"type": "none"},
                "description": lit(body),
            }],
        }
    return out


def render_runtime_bridge(compendium: dict, lore_docs: dict, id_map: dict[str, str]) -> str:
    docs_by_v6 = {}
    for doc in lore_docs["documents"]:
        docs_by_v6.setdefault(doc["unlock_quest_id"], []).append(doc["guide_id"])

    quest_rows = []
    auto_dlgs = {
        "M08": "svs:dlg_10",
        "M20": "svs:dlg_16",
        "M24": "svs:dlg_18",
        "LB03": "svs:bond_symbiote_hive_call",
        "M25": "svs:dlg_19b",
        "LB04": "svs:dlg_20a",
        "M26": "svs:dlg_20b",
    }
    for b in compendium["bosses"]:
        if b["role"] not in ("main", "bounty"):
            continue
        slot = b["slot"]
        aq_id = f"svs:main_{slot.lower()}" if b["role"] == "main" else f"svs:bounty_{slot.lower()}"
        obj_id = f"svs:ftb_{slot.lower()}"
        ftb_hex = id_map.get(b["ftb_v61_quest_key"])
        if not ftb_hex:
            raise ValueError(f"Missing FTB hex mapping for {slot} / {b['ftb_v61_quest_key']}")
        row = {
            "slot": slot,
            "aqId": aq_id,
            "ftbId": ftb_hex,
            "objId": obj_id,
            "autoTrack": b["role"] == "main",
            "guides": docs_by_v6.get(b["v6_quest_id"], []),
            "autoDlg": auto_dlgs.get(slot),
        }
        quest_rows.append(row)

    sys_guides = [f"svs:sys_{i:02d}" for i in range(1, 9)]
    arena_ids = ["rhyza", "duneshockler", "cornelia", "melkor", "nightlord"]

    lines = [
        "// Opt-in Full v6 Arc Quest 1.0.9 运行时同步与演出桥接（AQ-3）。",
        "// 职责：1) 注册 5 处指定场地自定义路标解析器；2) 只读同步 FTB v6.1 -> 30 条 Arc Quest 追踪条目；",
        "//       3) 解锁 8 份系统指南与 10 篇残界文献；4) 非侵入式共生阶段/关键剧情单次演出触发。",
        "// 严禁绕过 FTB 发放物品/经验或篡改击杀进度。",
        "// Rhino 守则：不在控制流块或 try/catch 内声明 const/let。",
        "",
        "const SVSAQ6_API = Java.loadClass('org.arcadia.arc_quest.api.ArcQuestAPI')",
        "const SVSAQ6_DialogueReg = Java.loadClass('org.arcadia.arc_quest.dialogue.registry.DialogueRegistry')",
        "const SVSAQ6_SessionMgr = Java.loadClass('org.arcadia.arc_quest.dialogue.runtime.DialogueSessionManager')",
        "const SVSAQ6_PlayerMgr = Java.loadClass('org.arcadia.arc_quest.questplayer.ArcQuestPlayerManager')",
        "const SVSAQ6_Progress = Java.loadClass('org.arcadia.arc_quest.quest.logic.QuestProgressHandler')",
        "const SVSAQ6_Tracked = Java.loadClass('org.arcadia.arc_quest.quest.service.TrackedQuestService')",
        "const SVSAQ6_Events = Java.loadClass('org.arcadia.arc_quest.quest.tracking.QuestEventManager')",
        "const SVSAQ6_ResolvedTarget = Java.loadClass('org.arcadia.arc_quest.questmarker.api.ResolvedMarkTarget')",
        "const SVSAQ6_GuideUnlock = Java.loadClass('org.arcadia.arc_quest.guide.runtime.GuideUnlockService')",
        "const SVSAQ6_QuestFile = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')",
        "const SVSAQ6_Team = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')",
        "const SVSAQ6_ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')",
        "const SVSAQ6_ServerPlayer = Java.loadClass('net.minecraft.server.level.ServerPlayer')",
        "",
        "const SVSAQ6_ARENAS = " + json.dumps(arena_ids, ensure_ascii=False),
        "const SVSAQ6_SYS_GUIDES = " + json.dumps(sys_guides, ensure_ascii=False),
        "const SVSAQ6_QUESTS = " + json.dumps(quest_rows, ensure_ascii=False, indent=2),
        "",
        "const SVSAQ6_TALK_MAP = {",
        "  shenmo: 'svs:dlg_01',",
        "  hongtie: 'svs:dlg_02',",
        "  symbiote: 'svs:dlg_03',",
        "  compass: 'svs:dlg_04',",
        "  faceless: 'svs:dlg_14',",
        "  hive_call: 'svs:bond_symbiote_hive_call'",
        "}",
        "",
        "const SVSAQ6_SYMBIOTE_STAGE_DLGS = {",
        "  ATTACHED: 'svs:dlg_03',",
        "  INTEGRATED: 'svs:bond_symbiote_integrated',",
        "  COOPERATIVE: 'svs:bond_symbiote_cooperative',",
        "  DOMINANT: 'svs:bond_symbiote_dominant'",
        "}",
        "",
        "const SVSAQ6_BOND_PROGRESSION = {",
        "  shenmo: [",
        "    { ftbId: '00023CECA0D0BC78', dlg: 'svs:bond_shenmo_act_3' },",
        "    { ftbId: '000A900672016711', dlg: 'svs:bond_shenmo_act_2' },",
        "    { ftbId: '00061B759620BDF7', dlg: 'svs:bond_shenmo_act_1' }",
        "  ],",
        "  hongtie: [",
        "    { ftbId: '0004DE0294D1E4EC', dlg: 'svs:bond_hongtie_act_3' },",
        "    { ftbId: '00081CE075F9D070', dlg: 'svs:bond_hongtie_act_2' },",
        "    { ftbId: '000A9882E1873805', dlg: 'svs:bond_hongtie_act_1' }",
        "  ],",
        "  compass: [",
        "    { ftbId: '00023CECA0D0BC78', dlg: 'svs:bond_compass0_act_3' },",
        "    { ftbId: '000B445A2E66B056', dlg: 'svs:bond_compass0_act_2' },",
        "    { ftbId: '000A900672016711', dlg: 'svs:bond_compass0_act_1' }",
        "  ],",
        "  faceless: [",
        "    { ftbId: '000459ED7F2EF366', dlg: 'svs:bond_faceless_scribe_act_2' },",
        "    { ftbId: '000B445A2E66B056', dlg: 'svs:bond_faceless_scribe_act_1' }",
        "  ],",
        "  symbiote: [",
        "    { ftbId: '000B445A2E66B056', dlg: 'svs:bond_symbiote_hive_call' }",
        "  ]",
        "}",
        "",
        "let svsaq6ResolversBound = false",
        "let svsaq6Ticks = 0",
        "let svsaq6Warnings = {}",
        "",
        "function svsaq6Warn(key, err) {",
        "  if (svsaq6Warnings[key]) return",
        "  svsaq6Warnings[key] = true",
        "  console.warn('[SVS-AQ6] ' + key + ': ' + err)",
        "}",
        "",
        "function svsaq6ResolveArena(arenaId, player) {",
        "  let state = null",
        "  if (!player) return null",
        "  try {",
        "    state = global.svsChallengeState ? global.svsChallengeState(player, arenaId) : null",
        "    if (!state || !state.bound || state.completed) return null",
        "    return SVSAQ6_ResolvedTarget.position(state.x + 0.5, state.y + 1.5, state.z + 0.5, 'minecraft:overworld')",
        "  } catch (e) {",
        "    svsaq6Warn('resolve_' + arenaId, e)",
        "    return null",
        "  }",
        "}",
        "",
        "function svsaq6EnsureResolvers() {",
        "  let aid = ''",
        "  if (svsaq6ResolversBound) return",
        "  try {",
        "    for (let i = 0; i < SVSAQ6_ARENAS.length; i++) {",
        "      aid = SVSAQ6_ARENAS[i]",
        "      SVSAQ6_API.registerMarkTargetResolver('svs:' + aid + '_site', ((idCopy) => (player, level, obj) => svsaq6ResolveArena(idCopy, player))(aid))",
        "    }",
        "    svsaq6ResolversBound = true",
        "  } catch (e) {",
        "    svsaq6Warn('bind_resolvers', e)",
        "  }",
        "}",
        "",
        "function svsaq6OpenDialogue(player, treeId) {",
        "  let reg = null, mgr = null, tree = null",
        "  if (!(player instanceof SVSAQ6_ServerPlayer)) return 0",
        "  try {",
        "    reg = SVSAQ6_DialogueReg.INSTANCE",
        "    mgr = SVSAQ6_SessionMgr.INSTANCE",
        "    if (!reg || !mgr || mgr.isInDialogue(player)) return 0",
        "    tree = reg.get(treeId)",
        "    if (!tree) {",
        "      player.tell('§c未找到对话树：' + treeId)",
        "      return 0",
        "    }",
        "    mgr.startDialogue(player, tree)",
        "    return 1",
        "  } catch (e) {",
        "    svsaq6Warn('open_' + treeId, e)",
        "    return 0",
        "  }",
        "}",
        "",
        "function svsaq6GrantGuide(guideSvc, player, gid, pd) {",
        "  const key = 'svs_aq_guide_' + gid.replace(':', '_')",
        "  if (pd.getBoolean(key)) return false",
        "  pd.putBoolean(key, true)",
        "  try {",
        "    guideSvc.grant(player, new SVSAQ6_ResourceLocation(gid))",
        "    return true",
        "  } catch (e) {",
        "    svsaq6Warn('guide_' + gid, e)",
        "    return false",
        "  }",
        "}",
        "",
        "function svsaq6SyncPlayer(player) {",
        "  let file = null, team = null, aqPlayer = null, guideSvc = null, pd = null",
        "  let row = null, q = null, canStart = false, isDone = false, active = false, done = false",
        "  let triggeredDlg = false, gid = '', bond = '', stageDlg = '', autoKey = ''",
        "  if (!(player instanceof SVSAQ6_ServerPlayer)) return null",
        "  svsaq6EnsureResolvers()",
        "  try {",
        "    file = SVSAQ6_QuestFile.INSTANCE",
        "    team = SVSAQ6_Team.get(player)",
        "    aqPlayer = SVSAQ6_PlayerMgr.getOrCreate(player)",
        "    if (!file || !team || !aqPlayer) return null",
        "    pd = player.getPersistentData()",
        "    guideSvc = new SVSAQ6_GuideUnlock()",
        "    if (!pd.getBoolean('svs_aq_sys_guides')) {",
        "      pd.putBoolean('svs_aq_sys_guides', true)",
        "      for (let si = 0; si < SVSAQ6_SYS_GUIDES.length; si++) {",
        "        svsaq6GrantGuide(guideSvc, player, SVSAQ6_SYS_GUIDES[si], pd)",
        "      }",
        "    }",
        "    for (let qi = 0; qi < SVSAQ6_QUESTS.length; qi++) {",
        "      row = SVSAQ6_QUESTS[qi]",
        "      q = file.getQuest(file.getID(row.ftbId))",
        "      if (!q) continue",
        "      isDone = !!team.isCompleted(q)",
        "      canStart = isDone || !!team.canStartTasks(q)",
        "      if (!canStart) continue",
        "      active = !!aqPlayer.isQuestActive(row.aqId)",
        "      done = !!aqPlayer.isQuestCompleted(row.aqId)",
        "      if (!active && !done) {",
        "        if (SVSAQ6_Progress.acceptQuest(player, row.aqId)) {",
        "          if (isDone) SVSAQ6_Events.notifyCustom(player, new SVSAQ6_ResourceLocation(row.objId), 1)",
        "          else if (row.autoTrack) SVSAQ6_Tracked.trackIfAbsent(player, row.aqId)",
        "        }",
        "      } else if (active && !done && isDone) {",
        "        SVSAQ6_Events.notifyCustom(player, new SVSAQ6_ResourceLocation(row.objId), 1)",
        "      }",
        "      if (isDone && row.guides && row.guides.length) {",
        "        for (let gi = 0; gi < row.guides.length; gi++) {",
        "          gid = row.guides[gi]",
        "          svsaq6GrantGuide(guideSvc, player, gid, pd)",
        "        }",
        "      }",
        "      if (isDone && row.autoDlg && !triggeredDlg) {",
        "        autoKey = 'svs_aq_auto_' + row.autoDlg",
        "        if (!pd.getBoolean(autoKey) && !SVSAQ6_SessionMgr.INSTANCE.isInDialogue(player)) {",
        "          pd.putBoolean(autoKey, true)",
        "          if (svsaq6OpenDialogue(player, row.autoDlg)) triggeredDlg = true",
        "        }",
        "      }",
        "    }",
        "    bond = String(pd.getString('svs_bond_applied'))",
        "    stageDlg = SVSAQ6_SYMBIOTE_STAGE_DLGS[bond] || ''",
        "    if (stageDlg && !triggeredDlg) {",
        "      autoKey = 'svs_aq_auto_' + stageDlg",
        "      if (!pd.getBoolean(autoKey) && !SVSAQ6_SessionMgr.INSTANCE.isInDialogue(player)) {",
        "        pd.putBoolean(autoKey, true)",
        "        svsaq6OpenDialogue(player, stageDlg)",
        "      }",
        "    }",
        "    return { activeCount: SVSAQ6_QUESTS.length }",
        "  } catch (e) {",
        "    svsaq6Warn('sync_player', e)",
        "    return null",
        "  }",
        "}",
        "",
        "function svsaq6OpenBond(player, role) {",
        "  const rules = SVSAQ6_BOND_PROGRESSION[role] || []",
        "  const file = SVSAQ6_QuestFile.INSTANCE",
        "  const team = SVSAQ6_Team.get(player)",
        "  let chosen = SVSAQ6_TALK_MAP[role] || '', rule = null, q = null",
        "  if (file && team) {",
        "    for (let i = 0; i < rules.length; i++) {",
        "      rule = rules[i]",
        "      q = file.getQuest(file.getID(rule.ftbId))",
        "      if (q && team.isCompleted(q)) {",
        "        chosen = rule.dlg",
        "        break",
        "      }",
        "    }",
        "  }",
        "  return chosen ? svsaq6OpenDialogue(player, chosen) : 0",
        "}",
        "",
        "function svsaq6Status(player) {",
        "  let aqPlayer = null, completed = 0, active = 0, guides = 0, row = null",
        "  if (!(player instanceof SVSAQ6_ServerPlayer)) return 0",
        "  try {",
        "    aqPlayer = SVSAQ6_PlayerMgr.getOrCreate(player)",
        "    if (!aqPlayer) return 0",
        "    for (let i = 0; i < SVSAQ6_QUESTS.length; i++) {",
        "      row = SVSAQ6_QUESTS[i]",
        "      if (aqPlayer.isQuestCompleted(row.aqId)) completed++",
        "      else if (aqPlayer.isQuestActive(row.aqId)) active++",
        "    }",
        "    if (aqPlayer.getUnlockedGuides) guides = aqPlayer.getUnlockedGuides().size()",
        "    player.tell('§6[SvS v6 Story] §a已完成追踪: ' + completed + '/' + SVSAQ6_QUESTS.length + ' | 进行中: ' + active + ' | 已解锁档案: ' + guides)",
        "    return 1",
        "  } catch (e) {",
        "    svsaq6Warn('status', e)",
        "    return 0",
        "  }",
        "}",
        "",
        "ServerEvents.loaded(event => {",
        "  svsaq6EnsureResolvers()",
        "})",
        "",
        "ServerEvents.tick(event => {",
        "  svsaq6Ticks++",
        "  if (svsaq6Ticks % 40 !== 0) return",
        "  svsaq6EnsureResolvers()",
        "  const players = event.server.getPlayers()",
        "  for (let i = 0; i < players.size(); i++) {",
        "    svsaq6SyncPlayer(players.get(i))",
        "  }",
        "})",
        "",
        "// 随身呼唤零号罗盘：仅限【潜行 + 右键】探险家指南针触发，不干扰站立右键常规结构定位",
        "ItemEvents.rightClicked('explorerscompass:explorerscompass', event => {",
        "  if (!event.player || !event.player.isCrouching()) return",
        "  if (svsaq6OpenBond(event.player, 'compass') > 0) event.cancel()",
        "})",
        "",
        "ServerEvents.commandRegistry(event => {",
        "  const literal = name => event.commands.literal(name)",
        "  const story = literal('story')",
        "  const talk = literal('talk')",
        "  Object.keys(SVSAQ6_TALK_MAP).forEach(role => {",
        "    talk.then(literal(role).executes(ctx => ctx.source.player ? svsaq6OpenDialogue(ctx.source.player, SVSAQ6_TALK_MAP[role]) : 0))",
        "  })",
        "  const bond = literal('bond')",
        "  Object.keys(SVSAQ6_BOND_PROGRESSION).forEach(role => {",
        "    bond.then(literal(role).executes(ctx => ctx.source.player ? svsaq6OpenBond(ctx.source.player, role) : 0))",
        "  })",
        "  story.then(talk)",
        "  story.then(bond)",
        "  story.then(literal('sync').executes(ctx => ctx.source.player && svsaq6SyncPlayer(ctx.source.player) ? 1 : 0))",
        "  story.then(literal('status').executes(ctx => ctx.source.player ? svsaq6Status(ctx.source.player) : 0))",
        "  event.register(literal('svs').then(story))",
        "})",
        "",
    ]
    return "\n".join(lines)


def clean_write(folder: Path, items: dict[str, dict]) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.json"):
        old.unlink()
    written = []
    for k, payload in sorted(items.items()):
        slug = k.split(":", 1)[1] + ".json"
        p = folder / slug
        p.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written.append(p)
    return written


def main() -> None:
    dlgs_ir = json.loads((DATA / "npcs" / "dialogues_ir_v6.json").read_text(encoding="utf-8"))
    bonds = json.loads((DATA / "npcs" / "npc_bond_arcs_v6.json").read_text(encoding="utf-8"))
    lore_docs = json.loads((DATA / "lore" / "remnant_archives_v6.json").read_text(encoding="utf-8"))
    compendium = json.loads((DATA / "bosses" / "boss_compendium_v6.json").read_text(encoding="utf-8"))
    main_qs = json.loads((DATA / "quests" / "main_quests.json").read_text(encoding="utf-8"))
    bounty_qs = json.loads((DATA / "quests" / "bounty_quests.json").read_text(encoding="utf-8"))
    script_md = (ROOT / "docs" / "RPG对话剧本库_v6_全阶段与支线.md").read_text(encoding="utf-8")
    sys_md = (ROOT / "docs" / "系统文案_职业武库与物品Lore_v6.md").read_text(encoding="utf-8")
    id_map = {
        r["ftb_key"]: r["ftb_quest_id"]
        for r in json.loads((DATA / "quests" / "ftb_v61_id_mapping.json").read_text(encoding="utf-8"))["mappings"]
    }

    ir_by_id = {n["node_id"]: n for n in dlgs_ir["nodes"]}
    dialogues = {}
    root_ir_ids = [
        n["node_id"] for n in dlgs_ir["nodes"]
        if not re.search(r"-R\d+$|-SAGE$", n["node_id"])
    ]
    for rid in root_ir_ids:
        tid = "svs:" + rid.lower().replace("-", "_")
        dialogues[tid] = compile_ir_tree(tid, rid, ir_by_id)

    dialogues.update(compile_bond_arcs(bonds))
    dialogues.update(compile_bdlg_from_md(script_md))

    quests = compile_quests(compendium, main_qs, bounty_qs, lore_docs)
    guides = compile_guides(lore_docs, sys_md)
    runtime_js = render_runtime_bridge(compendium, lore_docs, id_map)

    clean_write(OUT_BASE / "dialogues", dialogues)
    clean_write(OUT_BASE / "quests", quests)
    clean_write(OUT_BASE / "guides", guides)
    (V6 / "scripts" / "svs_arcquest_v6_runtime.js").write_text(runtime_js, encoding="utf-8")

    print(f"Compiled full v6 Arc Quest datapack: dialogues={len(dialogues)}, quests={len(quests)}, guides={len(guides)} + svs_arcquest_v6_runtime.js")


if __name__ == "__main__":
    main()
