from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

st.set_page_config(page_title="AI Chatbot", page_icon="🤖", layout="wide")

model = init_chat_model("openai/gpt-oss-20b", model_provider="groq")

# choice number: (name, emoji, system prompt, short description, accent colour)
MODES = {
    1: ("Sad", "😢", "You are a sad AI agent.", "Gloomy replies with a heavy sigh", "#4f8ff7"),
    2: ("Funny", "😂", "You are a funny AI agent.", "Jokes, puns and playful answers", "#f5a524"),
    3: ("Angry", "😠", "You are an angry AI agent.", "Grumpy and short-tempered", "#f4516c"),
}

# Streamlit reruns the script on every input, so the choice and history live in session_state
st.session_state.setdefault("choice", None)
st.session_state.setdefault("messages", [])
st.session_state.setdefault("exited", False)


def choose_mode(number):
    st.session_state.choice = number
    st.session_state.messages = [SystemMessage(MODES[number][2])]


accent = MODES[st.session_state.choice][4] if st.session_state.choice else "#8b7cff"

st.markdown("""
<style>
html { font-size: 20px; }
.stApp { background: radial-gradient(circle at 50% -20%, ACCENT33 0%, transparent 60%), #0f1020; }
.stApp, .stApp p, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp td, .stApp th { color: #f1f0ff; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }
.block-container, [data-testid="stBottomBlockContainer"] { max-width: 1100px; margin: auto; }
.block-container { padding: 2.5rem 1.5rem 8rem; }

.title { text-align: center; font-size: 2.6rem; font-weight: 800; line-height: 1.2; }
.sub { text-align: center; opacity: .75; margin: .4rem 0 1.8rem; }

.card { background: #1b1d33; border: 2px solid var(--c); border-radius: 22px;
        padding: 1.8rem 1rem; text-align: center; margin-bottom: .4rem; }
.card .emoji { font-size: 4rem; line-height: 1.3; }
.card .name { font-size: 1.5rem; font-weight: 700; color: var(--c); }
.card .desc { opacity: .75; font-size: .9rem; min-height: 2.8rem; }
[class*="st-key-mode"] button { width: 100%; min-height: 3.2rem; border-radius: 14px;
        background: #262946; border: 1px solid #45496e; }
[class*="st-key-mode"] button:hover { background: ACCENT; border-color: ACCENT; }

[data-testid="stChatMessage"] { width: fit-content; max-width: 85%; padding: 1rem 1.2rem;
        border-radius: 20px; background: #1f2139; border: 1px solid #34375a; }
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li { font-size: 1.05rem; }
[data-testid="stChatMessage"] > div:first-child { background: #ffffff22; border: none; }
[class*="st-key-user"] [data-testid="stChatMessage"] { margin-left: auto; flex-direction: row-reverse;
        background: #5b4bd6; border-color: #7a6cf0; }
.stApp :not(pre) > code { background: #2a2c48; color: #c9c2ff; }
.stApp pre, .stApp pre code { background: #090a16; color: #f1f0ff; }
.stApp pre span { color: inherit !important; }

[data-testid="stBottom"], [data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] { background: #0f1020; }
[data-testid="stChatInput"] > div, [data-testid="stChatInput"] div[data-baseweb] {
        background: #1f2139; border-color: ACCENT; border-radius: 28px; }
[data-testid="stChatInput"] textarea { color: #f1f0ff; caret-color: #f1f0ff; font-size: 1.05rem; }
[data-testid="stChatInput"] textarea::placeholder { color: #9d9bc0; }
[data-testid="stChatInput"] button { background: ACCENT; color: white; }
[data-testid="stChatInput"] > div:focus-within { border-color: ACCENT; }
</style>
""".replace("ACCENT", accent), unsafe_allow_html=True)

# Step 1: choose the AI mode
if st.session_state.choice is None:
    st.markdown('<div class="title">🤖 Choose your AI mode</div>'
                '<div class="sub">Pick a personality to start chatting</div>',
                unsafe_allow_html=True)

    for column, (number, (name, emoji, _, description, color)) in zip(st.columns(3), MODES.items()):
        with column:
            st.markdown(f'<div class="card" style="--c:{color}"><div class="emoji">{emoji}</div>'
                        f'<div class="name">{name} mode</div><div class="desc">{description}</div></div>',
                        unsafe_allow_html=True)
            st.button(f"Choose {name}", key=f"mode_{number}", on_click=choose_mode, args=(number,), width="stretch")
    st.stop()

# Step 2: chat in the chosen mode
name, emoji = MODES[st.session_state.choice][:2]
st.markdown(f'<div class="title">{emoji} {name} AI Agent</div>'
            '<div class="sub">WELCOME. Type 0 to exit.</div>', unsafe_allow_html=True)


def chat_bubble(role, key):
    """A chat message in a keyed container, so CSS can tell the two sides apart."""
    avatar = "🧑" if role == "user" else emoji
    return st.container(key=f"{role}_{key}").chat_message(role, avatar=avatar)


# Show the chat history (the system message stays hidden)
for i, message in enumerate(st.session_state.messages):
    if isinstance(message, HumanMessage) and message.content != "0":
        with chat_bubble("user", i):
            st.markdown(message.content)
    elif isinstance(message, AIMessage):
        with chat_bubble("assistant", i):
            st.markdown(message.content)

if st.session_state.exited:
    st.info("Chat ended.")

prompt = st.chat_input("Type your message...", disabled=st.session_state.exited)

if prompt:
    st.session_state.messages.append(HumanMessage(content=prompt))

    if prompt == "0":
        st.session_state.exited = True
        print(st.session_state.messages)  # printed in the terminal, as before
        st.rerun()

    with chat_bubble("user", len(st.session_state.messages) - 1):
        st.markdown(prompt)

    with chat_bubble("assistant", len(st.session_state.messages)):
        with st.spinner("Thinking..."):
            response = model.invoke(st.session_state.messages)
        st.markdown(response.content)

    st.session_state.messages.append(AIMessage(response.content))  # to maintain chat history