import streamlit as st
import pandas as pd
import sys
import os

# Ensure root can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from backend.app.services.chat_manager import ChatManager

def chat_page():
    st.header("💬 Chat with IntelliInsight AI")
    st.markdown("Have a natural, multi-turn conversation with your data.")
    
    # Initialize the ChatManager in session state if it doesn't exist
    if "adv_chat_manager" not in st.session_state:
        # Fallback to empty df if not loaded from main app
        df = st.session_state.get('df', pd.DataFrame({'status': ['No data loaded']}))
        st.session_state.adv_chat_manager = ChatManager(df)
        
    # Expose clear button
    if st.button("Clear Conversation Memory"):
        st.session_state.adv_chat_manager.clear_conversation()
        st.rerun()

    # Render History directly from the memory manager
    history = st.session_state.adv_chat_manager.get_history()
    for turn in history:
        with st.chat_message("user"):
            st.markdown(turn['user'])
        with st.chat_message("assistant"):
            st.markdown(turn['ai'])
            # Render tracked context
            if turn.get('context'):
                with st.expander("Understood Context"):
                    st.json(turn['context'])

    # Handle input
    if prompt := st.chat_input("Ask a follow-up question (e.g., 'What about last month?'):"):
        
        # User message
        with st.chat_message("user"):
            st.markdown(prompt)
            
        # Assistant Response
        with st.chat_message("assistant"):
            with st.spinner("Thinking (and checking memory)..."):
                result = st.session_state.adv_chat_manager.process_query(prompt)
                st.markdown(result.get("response", "Error processing request."))
                if result.get("context"):
                    with st.expander("Understood Context"):
                        st.json(result["context"])
        
        # Force rerun to keep things clean and snappy
        st.rerun()

if __name__ == "__main__":
    chat_page()
