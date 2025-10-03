__import__('pysqlite3')
import sys
sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
#End to fix
import streamlit as st
from supporting_function import (
    extract_video_id,
    get_important_topics,
    translate_transcript,
    get_transcript,generate_notes,
    create_chunks,
    create_vectore_store,
    rag_answer
    )

#---Sidebar(Inputs)------
with st.sidebar:
    st.title("VidSynth AI")
    st.markdown("----")
    st.markdown("Transform any YouTube video into key topics, a podcast, or a chatbot.")
    st.markdown("### Input Details")

    youtube_url=st.text_input("Youtube URL",placeholder="https://www.youtube.com/watch?y=...")
    Language = st.text_input("Video Language Code",placeholder="e.g., en,hi,es")

    task_option = st.radio(
        "Choose what you want to generate:",
        ['Chat With Video','Notes For You']

    )

    submit_button = st.button("Start Processing")
    st.markdown("---")
    #The "New Chat" button has been removed from here.

#---Main Page---
st.title("Youtube Content Synthesizer")
st.markdown("Paste a video link and select a task from the sidebar.")

# Processing Flow
if submit_button:
    if youtube_url and Language:
        video_id = extract_video_id(youtube_url)
        if video_id:
            with st.spinner("Step 1/3: Fetching Transcript...."):
                full_transcript = get_transcript(video_id,language=[Language])
                if Language != 'en':
                    with st.spinner("Step 1.5/3: Translating Transcript into english This makes few seconds"):
                        full_transcript = translate_transcript(full_transcript)

            if task_option == "Notes For You":
                with st.spinner("Step 2/3: Extracting Important topics..."):
                    important_topics = get_important_topics(full_transcript)
                    st.subheader("Important Topics")
                    st.write(important_topics)
                
                with st.spinner("Step 3/3: Generating notes for you."):
                    notes = generate_notes(full_transcript)
                    st.subheader("Notes for you")
                    st.write(notes)
                
                st.success("Summary and Notes Generated")
            
            if task_option == "Chat With Video":
                with st.spinner("Step 3/3: Creating Chunks and vector store.."):
                    chunks = create_chunks(full_transcript)
                    vectorstore = create_vectore_store(chunks)
                    st.session_state.vector_store = vectorstore

                st.session_state.messages = []
                st.success('Video is ready for chat.....')


# Chatbot Session
if task_option == "Chat With Video" and 'vector_store' in st.session_state:
    st.divider()
    st.subheader("Chat with Video")
    #Display the messages
    for message in st.session_state.get('messages',[]):
        if st.chat_message(message['role']):
            st.write(message['content'])

    #User input
    prompt = st.chat_input("Ask me anything about the video.")
    if prompt:
        st.session_state.messages.append({'role' : 'user','content' : prompt})
        with st.chat_message('user'):
            st.write(prompt)

        with st.chat_message("assistant"):
            response = rag_answer(prompt,st.session_state.vector_store)
            st.write(response)
        st.session_state.messages.append({'role' : 'assistant','content' : response })
        




