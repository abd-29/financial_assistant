import streamlit as st

from src.financial_assistant.llm import ask
from src.financial_assistant.tools import PortfolioTools

st.set_page_config(page_title="Financial Assistant", page_icon="💬")
st.title("Financial Assistant")
st.caption("Données fictives · SQLite · Ollama")
client_id = int(st.sidebar.selectbox("Client de démonstration", range(1, 101)))
model = st.sidebar.text_input("Modèle Ollama", "qwen3:4b")
st.sidebar.caption("Sélection de test, pas une authentification.")
if st.session_state.get("client_id") != client_id:
    st.session_state.client_id = client_id
    st.session_state.messages = []

tools = PortfolioTools(client_id)
st.metric("Solde espèces", f"{tools.get_balance()['total_cents'] / 100:,.2f} €")
with st.expander("Vérifier les données sans LLM"):
    st.dataframe(tools.get_transactions(), hide_index=True)
    st.dataframe(tools.get_positions(), hide_index=True)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if question := st.chat_input("Posez une question sur votre portefeuille"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        try:
            answer = ask(question, client_id, model)
        except NotImplementedError:
            answer = "Le LLM reste à connecter dans src/financial_assistant/llm.py."
        st.write(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
