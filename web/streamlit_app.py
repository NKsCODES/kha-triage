from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from run import process_inbox  # noqa: E402


@st.cache_data(show_spinner=False)
def load_demo_results() -> list[dict]:
    fixture = PROJECT_ROOT / "tests" / "fixtures" / "client-inbox.json"
    data = json.loads(fixture.read_text(encoding="utf-8"))
    return process_inbox(data)


st.set_page_config(page_title="KHA Inbox Triage Demo", page_icon="📨", layout="wide")
st.title("Kelvin Home Appliances · Inbox triage")
st.caption("Read-only demo using the bundled sanitized 24-message fixture. No inbox uploads or outbound replies.")

results = load_demo_results()
actions = Counter(row["action"] for row in results)
columns = st.columns(3)
columns[0].metric("Drafts supported by ticket data", actions.get("auto_draft", 0))
columns[1].metric("Human queue", actions.get("human_queue", 0))
columns[2].metric("Ignored sales spam", actions.get("ignore", 0))

st.subheader("Triage queue")
st.dataframe(
    [
        {
            "ID": row["id"],
            "Category": row["category"],
            "Ticket": row["ticket_id"] or "—",
            "Action": row["action"],
            "Priority": row["priority"],
            "Reason": row["reason"],
        }
        for row in results
    ],
    use_container_width=True,
    hide_index=True,
)

selected_id = st.selectbox("Inspect a message", [row["id"] for row in results])
selected = next(row for row in results if row["id"] == selected_id)
left, right = st.columns(2)
with left:
    st.markdown("**Redacted subject**")
    st.write(selected["subject"])
    st.markdown("**Redacted body**")
    st.write(selected["body"])
with right:
    st.markdown("**Draft reply**")
    st.write(selected["draft_reply"] or "No reply draft")
    if selected.get("agent_note"):
        st.info(selected["agent_note"])
    if selected.get("thread_history"):
        with st.expander("Redacted thread history"):
            st.json(selected["thread_history"])

st.download_button(
    "Download redacted results.json",
    data=json.dumps(results, ensure_ascii=False, indent=2),
    file_name="results.json",
    mime="application/json",
)

