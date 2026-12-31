import streamlit as st
import rag

st.set_page_config(page_title="Student Support Assistant", layout="centered")
st.markdown("""<style>
.header {background:linear-gradient(90deg,#2A6FA8);color:white;padding:20px 24px;border-radius:14px;margin-bottom:14px}
.header h1 {color:white;font-size:1.6rem;margin:0;padding:0}
.header p {margin:6px 0 0;opacity:.9}
[data-testid="stChatMessage"] {border:1px solid #E1E8F0;border-radius:12px;padding:12px}
[data-testid^="stChatMessageAvatar"] {display:none}
[data-testid="stAlertDynamicIcon"] {display:none}
</style>""", unsafe_allow_html=True)

history = st.session_state.setdefault("history", [])

with st.sidebar:
    st.subheader("Support Assistant")
    if st.button("New chat", use_container_width=True):
        history.clear()
    use_onto = st.toggle("Use ontology", True)
    st.caption(f"Local model: {rag.MODEL}")
    st.divider()
    st.markdown("**Need urgent help?**")
    st.error("Mental Health Helpline: **1926**\n\nCCCline: **1333**\n\nEmergency: **119**")
    st.caption("Chats are not saved to disk by this app. Do not enter names or ID numbers.")

st.markdown('<div class="header"><h1>Student Support Assistant</h1>'
            '<p>Preliminary guidance for undergraduates. Not a counsellor or therapist.</p></div>',
            unsafe_allow_html=True)

picked = None
if not history:
    st.markdown("#### How can I help you today?")
    examples = {"Study planning": "How can I plan my study week?",
                "Exam stress": "I am nervous about my exam next week",
                "Counselling": "How do I contact a counselling service?",
                "Fees and money": "I cannot pay my fees this semester"}
    cols = st.columns(2)
    for i, (label, question) in enumerate(examples.items()):
        if cols[i % 2].button(label, use_container_width=True):
            picked = question

typed = st.chat_input("Type your question here...")
q = typed or picked
if q:
    # join a clarification reply to the question that prompted it
    full = f"{history[-1][0]}. {q}" if history and history[-1][1]["type"] == "clarify" else q
    with st.spinner("Searching the knowledge base..."):
        try:
            history.append((q, rag.answer(full, use_onto)))
        except Exception as error:
            st.error(f"Could not get an answer. Check that Ollama is running and you ran ingest.py. ({error})")
    if picked and history:
        st.rerun()   # hide the example buttons

for question, r in history:
    with st.chat_message("user"):
        st.markdown("**You**")
        st.write(question)
    with st.chat_message("assistant"):
        st.markdown("**Assistant**")
        if r["type"] == "crisis":
            st.error(r["answer"])
            continue
        if r["type"] == "no_evidence":
            st.warning(r["answer"])
        else:
            st.markdown(r["answer"])
        with st.expander("How this answer was built"):
            st.write("**Response type:**", r["type"])
            if r["ontology"]:
                st.write("**Concerns detected:**", ", ".join(r["ontology"]["concerns"]) or "none")
                for fact in r["ontology"]["facts"]:
                    st.write("-", fact)
            for h in r["hits"]:
                st.markdown(f"**{h['file']}** (distance {h['distance']:.2f})")
                st.caption(h["text"])
