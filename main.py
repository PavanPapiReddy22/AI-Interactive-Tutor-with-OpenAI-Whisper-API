import streamlit as st
import tempfile
import base64
from ai_core import generate_questions, get_feedback, transcribe_audio, synthesize_speech
from streamlit_webrtc import webrtc_streamer, WebRtcMode


st.title("🧠 AI Conversational Tutor")

# --- Helper function for playing audio via JavaScript ---
def play_audio(audio_data: bytes):
    """
    Plays audio in the browser by stopping any currently playing audio first.
    """
    b64_audio = base64.b64encode(audio_data).decode()
    js_code = f"""
        if (window.currentAudio) {{
            window.currentAudio.pause();
            window.currentAudio.currentTime = 0;
        }}
        window.currentAudio = new Audio("data:audio/mp3;base64,{b64_audio}");
        window.currentAudio.play().catch(e => console.error("Autoplay was prevented:", e));
    """
    st.components.v1.html(f"<script>{js_code}</script>", height=0, width=0)


# --- Session State Initialization ---
if "app_state" not in st.session_state:
    st.session_state.app_state = "initial"
    st.session_state.questions = []
    st.session_state.current_question_index = 0
    st.session_state.current_question_audio = None
    st.session_state.material = ""

# --- Main App Logic (State Machine) ---

# State 1: Initial, waiting for material
if st.session_state.app_state == "initial":
    material = st.text_area("Paste your learning material here:", height=200, key="material_input")
    if st.button("Submit Material"):
        if material:
            with st.spinner("Processing material..."):
                st.session_state.material = material
                st.session_state.questions = generate_questions(st.session_state.material)
                st.session_state.current_question_index = 0
                st.session_state.app_state = "quiz_ready"
                st.rerun()
        else:
            st.warning("Please paste some material to start.")

# State 2: Material submitted, ready to start quiz
elif st.session_state.app_state == "quiz_ready":
    st.success("Your material is processed and the quiz is ready!")
    if st.button("▶️ Start Quiz"):
        with st.spinner("Loading question..."):
            question_text = st.session_state.questions[0]
            st.session_state.current_question_audio = synthesize_speech(question_text)
            st.session_state.app_state = "waiting_for_answer"
            st.rerun()

# State 3: Waiting for the user to answer or repeat
elif st.session_state.app_state == "waiting_for_answer":
    index = st.session_state.current_question_index
    question_text = st.session_state.questions[index]
    st.info(f"Question {index + 1}/{len(st.session_state.questions)}: {question_text}")

    # Play question audio here
    play_audio(st.session_state.current_question_audio)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔁 Repeat Question"):
            play_audio(st.session_state.current_question_audio)
    with col2:
        if st.button("🎤 Answer Question"):
            st.session_state.app_state = "listening"
            st.rerun()

# State 4: Listening for the user's answer
elif st.session_state.app_state == "listening":
    st.subheader("Listening... Record your answer now.")
    webrtc_ctx = webrtc_streamer(
        key="audio-recorder",
        mode=WebRtcMode.SENDONLY,
        audio_receiver_size=1024,
        media_stream_constraints={"audio": True, "video": False},
    )
    if st.button("I'm done speaking"):
        if webrtc_ctx and webrtc_ctx.audio_receiver:
            audio_frames = webrtc_ctx.audio_receiver.get_frames()
            if audio_frames:
                sound = b"".join([frame.to_ndarray().tobytes() for frame in audio_frames])
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmpfile:
                    with open(tmpfile.name, "wb") as f:
                        f.write(sound)
                    st.session_state.audio_file_path = tmpfile.name
                st.session_state.app_state = "processing_answer"
                st.rerun()

# State 5: Showing feedback
elif st.session_state.app_state == "showing_feedback":
    st.success("Here's my feedback...")
    play_audio(st.session_state.feedback_audio)

    index = st.session_state.current_question_index
    if index < len(st.session_state.questions) - 1:
        if st.button("Next Question"):
            st.session_state.current_question_index += 1
            with st.spinner("Loading next question..."):
                next_question_text = st.session_state.questions[st.session_state.current_question_index]
                st.session_state.current_question_audio = synthesize_speech(next_question_text)
            st.session_state.app_state = "waiting_for_answer"
            st.rerun()
    else:
        st.success("Quiz complete! Well done! 🎉")
        st.balloons()
        if st.button("Start New Quiz"):
            st.session_state.app_state = "initial"
            st.rerun()

# State 6: Processing answer separately
elif st.session_state.app_state == "processing_answer":
    with st.spinner("Thinking..."):
        transcript = transcribe_audio(st.session_state.audio_file_path)
        index = st.session_state.current_question_index
        question_text = st.session_state.questions[index]
        feedback_text = get_feedback(st.session_state.material, question_text, transcript)
        st.session_state.feedback_audio = synthesize_speech(feedback_text)
        st.session_state.app_state = "showing_feedback"
        st.rerun()
