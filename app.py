import streamlit as st

st.set_page_config(
    page_title="Robotics Learning Assistant",
    page_icon="🤖"
)

st.title("🤖 Robotics Learning Assistant")

st.write("Welcome to your Robotics Learning Portal!")

st.subheader("Ask your learning assistant")

question = st.chat_input("What coding file do you need?")

if question:
    st.chat_message("user").write(question)

    st.chat_message("assistant").write(
        "Welcome! I will help you find robotics coding resources."
    )
