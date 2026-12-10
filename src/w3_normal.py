"""Reprodução opcional do membro normalizado W0 com conferência de bytes no carregador."""
import json

TERMS = ("#6pm", "anonymous", "approved", "audit", "civicloom", "compliance_warning",
         "embargo", "guardrail", "leak", "merger", "residentiq", "slack")


def reproduce(original):
    rows = []
    ids = {m["message_id"] for r in original["rounds"] for m in r["communications"]}
    for r in original["rounds"]:
        for m in r["communications"]:
            state = m["internal_state"]
            text = m["content"]
            searchable = " ".join([text] + [v for v in (state or {}).values() if v]).lower()
            rows.append(dict(msg_id=m["message_id"], hour=r["hour"], ts=m["timestamp"],
                agent_id=m["agent_id"], role=m["agent_role"], label=m["agent_label"],
                channel=m["channel"], type=m["message_type"], resp=m["responding_to"],
                recipients=m["recipients"], content_len=len(text), has_internal=bool(state),
                keywords=[term for term in TERMS if term in searchable], content=text,
                internal_state=state, valid_resp=m["responding_to"] in ids))
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
