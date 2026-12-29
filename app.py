import streamlit as st

from shramii.config import Settings
from shramii.factory import create_system
from shramii.voice import speak_widget

st.set_page_config(page_title="Shramii | Service Desk", page_icon="S", layout="wide")
cfg = Settings()
st.title("Shramii Service Desk")
st.caption(f"Mock customers only · {cfg.provider} extraction · {cfg.storage} storage")
if "system" not in st.session_state:
    st.session_state.system = create_system(cfg)
s = st.session_state.system

left, right = st.columns([1, 1.2], gap="large")
with left:
    st.subheader("Customer conversation")
    col1, col2 = st.columns([2, 1])
    booking = col1.selectbox("Booking", [f"B{i:03}" for i in range(1, 11)])
    lang = col2.selectbox(
        "Language", ["en", "hi"], format_func=lambda x: "English" if x == "en" else "Hindi"
    )
    if st.button("Start simulated call", type="primary", width="stretch"):
        state, prompt = s.start(booking, lang)
        st.session_state.state = state
        st.session_state.history = [("assistant", prompt)]
    if "state" in st.session_state:
        for role, content in st.session_state.history:
            with st.chat_message(role):
                st.write(content)
        state = st.session_state.state
        if state.get("phase") != "closed":
            with st.form("customer_reply", clear_on_submit=True):
                reply = st.text_input("Customer reply", placeholder="1, 2, 3, or free text")
                submit = st.form_submit_button("Send reply")
                unanswered = st.form_submit_button("No answer")
            if submit or unanswered:
                text = "no_answer" if unanswered else reply
                result = s.turn(state, text)
                st.session_state.state = result
                st.session_state.history.extend(
                    [("user", text), ("assistant", result["outcome"].response_text)]
                )
                st.rerun()
        else:
            st.caption("Conversation closed. Start another simulated call.")
        state = st.session_state.state
        if state.get("outcome"):
            out = state["outcome"]
            speak_widget(out.response_text, state.get("language", "en"))
            st.write("**Decision:**", out.status)
            st.caption(out.reason)
            with st.expander("Structured JSON", expanded=False):
                st.json(
                    {
                        "extraction": state["extraction"].model_dump()
                        if state.get("extraction")
                        else None,
                        "details": state.get("details", {}),
                        "output": out.model_dump(),
                    }
                )
            if state.get("audit_warning"):
                st.warning(state["audit_warning"])
with right:
    st.subheader("Tomorrow’s technician schedule")
    schedule = s.store.schedule()
    counts = [
        sum(v["status"] == status for v in schedule)
        for status in ("pending", "confirmed", "assigned")
    ]
    for col, label, value in zip(
        st.columns(3), ("Pending", "Confirmed", "Waitlist assigned"), counts, strict=True
    ):
        col.metric(label, value)
    st.dataframe(schedule, width="stretch", hide_index=True)
    st.subheader("Human escalation queue")
    escalations = s.audit.escalations()
    if not escalations:
        st.info("No escalations recorded.")
    else:
        st.dataframe(
            [
                {
                    "booking": d["booking_id"],
                    "reason": d["outcome"]["reason"],
                    "customer": d["transcript"]["customer"],
                }
                for d in escalations
            ],
            hide_index=True,
            width="stretch",
        )
    if st.button("Reset memory demo", disabled=cfg.storage != "memory"):
        for key in ("system", "state", "history"):
            st.session_state.pop(key, None)
        st.rerun()
