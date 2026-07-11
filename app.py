import streamlit as st
import os
import time
import sqlite3
import speech_recognition as sr
from datetime import datetime

# Import project functions
from tools.auth import (
    login, 
    get_security_question, 
    verify_security_answer, 
    reset_password
)
from tools.bank import (
    get_account_details,
    get_balance,
    get_bank_name,
    get_account_number,
    get_transactions,
    get_profile,
    get_government_schemes,
    get_loan_details,
    get_fd_rates,
    save_chat_message,
    get_chat_history
)
from crews.banking_crew import run_banking_crew
from tools.translator import translate_response
from audio.text_to_speech import speak

# --- PAGE SETUP ---
st.set_page_config(
    page_title="VoiceBankAI - AI Banking Assistant",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "language" not in st.session_state:
    st.session_state.language = "English"
if "theme" not in st.session_state:
    st.session_state.theme = "Light"
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "audio_path" not in st.session_state:
    st.session_state.audio_path = None
if "current_tab" not in st.session_state:
    st.session_state.current_tab = "Dashboard"
if "forgot_password" not in st.session_state:
    st.session_state.forgot_password = False
if "forgot_step" not in st.session_state:
    st.session_state.forgot_step = 1
if "recovery_user" not in st.session_state:
    st.session_state.recovery_user = ""

# Ensure audio directory exists
os.makedirs("audio", exist_ok=True)

# --- CUSTOM CSS FOR RICH AESTHETICS ---
def get_custom_css():
    theme = st.session_state.theme
    
    # CSS variables for light vs dark theme
    if theme == "Dark":
        bg_gradient = "linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #020617 100%)"
        text_color = "#f8fafc"
        card_bg = "rgba(15, 23, 42, 0.6)"
        card_border = "rgba(59, 130, 246, 0.3)"
        sidebar_bg = "#090d16"
        chat_user_bg = "linear-gradient(135deg, #2563eb, #1d4ed8)"
        chat_assistant_bg = "#1e293b"
        accent_color = "#3b82f6"
    else:
        bg_gradient = "linear-gradient(135deg, #f0f7ff 0%, #e0f2fe 50%, #ffffff 100%)"
        text_color = "#0f172a"
        card_bg = "rgba(255, 255, 255, 0.75)"
        card_border = "rgba(37, 99, 235, 0.15)"
        sidebar_bg = "#ffffff"
        chat_user_bg = "linear-gradient(135deg, #2563eb, #3b82f6)"
        chat_assistant_bg = "#f1f5f9"
        accent_color = "#2563eb"
        
    return f"""
    <style>
        /* General background */
        .stApp {{
            background: {bg_gradient} !important;
            color: {text_color} !important;
            font-family: 'Outfit', 'Inter', sans-serif;
        }}
        
        /* Glassmorphic Cards */
        .glass-card {{
            background: {card_bg};
            border: 1px solid {card_border};
            backdrop-filter: blur(12px);
            border-radius: 16px;
            padding: 24px;
            box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }}
        .glass-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 15px 35px -5px rgba(0, 0, 0, 0.15);
        }}
        
        /* Metric Styles */
        .metric-title {{
            font-size: 0.9rem;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 4px;
        }}
        .metric-value {{
            font-size: 1.8rem;
            font-weight: 700;
            color: {accent_color};
        }}
        
        /* Bank Debit Card Styling */
        .bank-card-container {{
            background: linear-gradient(135deg, #0284c7 0%, #0369a1 40%, #0f172a 100%);
            border-radius: 20px;
            padding: 25px;
            color: white;
            box-shadow: 0 20px 40px -15px rgba(2, 132, 199, 0.5);
            font-family: 'Courier New', monospace;
            position: relative;
            overflow: hidden;
            height: 220px;
            margin-bottom: 25px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }}
        .bank-card-container::before {{
            content: '';
            position: absolute;
            top: -20%;
            right: -10%;
            width: 180px;
            height: 180px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.05);
        }}
        .bank-chip {{
            width: 45px;
            height: 35px;
            background: linear-gradient(135deg, #e2e8f0 0%, #94a3b8 100%);
            border-radius: 6px;
            margin-bottom: 25px;
            position: relative;
            box-shadow: inset 0 1px 3px rgba(0,0,0,0.2);
        }}
        .bank-number {{
            font-size: 1.4rem;
            letter-spacing: 4px;
            margin-bottom: 20px;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.5);
        }}
        .bank-holder-label {{
            font-size: 0.65rem;
            color: #cbd5e1;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .bank-holder-name {{
            font-size: 0.95rem;
            letter-spacing: 2px;
            text-transform: uppercase;
        }}
        
        /* Chat Interface Styles */
        .chat-bubble {{
            padding: 12px 18px;
            border-radius: 18px;
            margin-bottom: 12px;
            max-width: 80%;
            line-height: 1.5;
            font-size: 0.95rem;
        }}
        .chat-user {{
            background: {chat_user_bg};
            color: white;
            margin-left: auto;
            border-bottom-right-radius: 4px;
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.2);
        }}
        .chat-assistant {{
            background: {chat_assistant_bg};
            color: {text_color};
            margin-right: auto;
            border-bottom-left-radius: 4px;
            border: 1px solid {card_border};
        }}
        
        /* Speaking / Waveform Animation */
        .voice-status-container {{
            display: flex;
            align-items: center;
            gap: 12px;
            margin-top: 8px;
            padding: 8px 16px;
            border-radius: 30px;
            background: rgba(59, 130, 246, 0.1);
            width: fit-content;
        }}
        .waveform {{
            display: flex;
            align-items: center;
            gap: 3px;
            height: 20px;
        }}
        .waveform .bar {{
            width: 3px;
            height: 8px;
            background-color: {accent_color};
            animation: bounce 0.8s ease-in-out infinite;
            border-radius: 2px;
        }}
        .waveform .bar:nth-child(2) {{ animation-delay: 0.15s; height: 16px; }}
        .waveform .bar:nth-child(3) {{ animation-delay: 0.3s; height: 20px; }}
        .waveform .bar:nth-child(4) {{ animation-delay: 0.45s; height: 12px; }}
        .waveform .bar:nth-child(5) {{ animation-delay: 0.6s; height: 6px; }}
        @keyframes bounce {{
            0%, 100% {{ transform: scaleY(1); }}
            50% {{ transform: scaleY(1.8); }}
        }}
        
        /* Typing indicator */
        .typing-dots span {{
            height: 6px;
            width: 6px;
            background: #94a3b8;
            border-radius: 50%;
            display: inline-block;
            animation: flash 1.4s infinite both;
            margin: 0 2px;
        }}
        .typing-dots span:nth-child(2) {{ animation-delay: .2s; }}
        .typing-dots span:nth-child(3) {{ animation-delay: .4s; }}
        @keyframes flash {{
            0% {{ opacity: .2; }}
            20% {{ opacity: 1; }}
            100% {{ opacity: .2; }}
        }}
    </style>
    """

st.markdown(get_custom_css(), unsafe_allow_html=True)

# Helper function to play audio response
def trigger_audio_playback(text_to_speak, language):
    audio_file = speak(text_to_speak, language=language, play_local=False)
    if audio_file and os.path.exists(audio_file):
        st.session_state.audio_path = audio_file

# --- SIDEBAR NAVIGATION ---
def render_sidebar():
    with st.sidebar:
        # Title and Subtitle with Logo
        st.markdown(
            """
            <div style="text-align: center; margin-bottom: 25px;">
                <h1 style="color: #2563eb; font-size: 2.2rem; font-weight: 800; margin-bottom: 0px;">🏦 VoiceBankAI</h1>
                <p style="color: #64748b; font-size: 0.95rem; font-weight: 500; margin-top: 0px;">AI Banking Assistant</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.divider()
        
        # User Welcome Card
        prof = get_profile(st.session_state.username)
        if prof:
            st.markdown(
                f"""
                <div class="glass-card" style="padding: 15px; margin-bottom: 20px; border-radius: 12px;">
                    <p style="margin: 0; color: #64748b; font-size: 0.8rem; text-transform: uppercase;">Logged In User</p>
                    <h4 style="margin: 0; font-size: 1.15rem; font-weight: 700;">👋 Hello, {prof['username'].capitalize()}!</h4>
                    <p style="margin: 5px 0 0 0; color: #3b82f6; font-size: 0.85rem;">📞 {prof['phone']}</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        # Navigation Options
        st.markdown("### Navigation")
        tabs = [
            ("📊 Dashboard", "Dashboard"),
            ("💳 Account Details", "Account"),
            ("💸 Transaction Statement", "Transactions"),
            ("🏛️ Government Schemes", "Schemes"),
            ("📈 Loan Information", "Loans"),
            ("💰 Fixed Deposits", "FD"),
            ("👤 My Profile", "Profile")
        ]
        
        for name, key in tabs:
            if st.button(name, use_container_width=True, key=f"nav_{key}"):
                st.session_state.current_tab = key
                
        st.divider()
        
        # Settings: Language Selector & Dark Mode Toggle
        st.markdown("### Settings")
        
        lang_options = ["English", "Telugu", "Hindi"]
        selected_lang = st.selectbox(
            "Preferred Language",
            lang_options,
            index=lang_options.index(st.session_state.language)
        )
        if selected_lang != st.session_state.language:
            st.session_state.language = selected_lang
            # Update user language in database
            conn = sqlite3.connect("voice_bank.db")
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET language=? WHERE username=?", (selected_lang, st.session_state.username))
            conn.commit()
            conn.close()
            st.success(f"Language changed to {selected_lang}!")
            st.rerun()

        # Dark/Light Mode
        theme_options = ["Light", "Dark"]
        selected_theme = st.radio(
            "Display Theme",
            theme_options,
            index=theme_options.index(st.session_state.theme),
            horizontal=True
        )
        if selected_theme != st.session_state.theme:
            st.session_state.theme = selected_theme
            st.rerun()
            
        st.divider()
        
        # Logout Button
        if st.button("🚪 Log Out", type="primary", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.chat_history = []
            st.session_state.audio_path = None
            st.success("Successfully logged out.")
            st.rerun()
            
        # Professional Footer
        st.markdown(
            """
            <div style="text-align: center; color: #94a3b8; font-size: 0.8rem; margin-top: 30px;">
                <p>© 2026 VoiceBankAI.<br>All rights secured.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

# --- LOGIN & RECOVERY SCREEN ---
def render_login():
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown(
            """
            <div class="glass-card" style="text-align: center; padding: 40px; border-radius: 20px;">
                <h1 style="color: #2563eb; font-weight: 800; font-size: 2.5rem; margin-bottom: 5px;">🏦 VoiceBankAI</h1>
                <h3 style="color: #64748b; font-weight: 500; font-size: 1.1rem; margin-top: 0px; margin-bottom: 30px;">
                    AI Voice Banking Portal
                </h3>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Forgotten Password UI
        if st.session_state.forgot_password:
            with st.form("forgot_password_form"):
                st.subheader("🔑 Password Recovery")
                
                if st.session_state.forgot_step == 1:
                    username_recovery = st.text_input("Enter Username")
                    submit_user = st.form_submit_button("Fetch Security Question")
                    
                    if submit_user:
                        question = get_security_question(username_recovery)
                        if question:
                            st.session_state.recovery_user = username_recovery
                            st.session_state.forgot_step = 2
                            st.rerun()
                        else:
                            st.error("Username not found.")
                            
                elif st.session_state.forgot_step == 2:
                    st.info(f"Question: {get_security_question(st.session_state.recovery_user)}")
                    answer_recovery = st.text_input("Enter Security Answer", type="password")
                    new_pass_recovery = st.text_input("Enter New Password", type="password")
                    submit_recovery = st.form_submit_button("Reset Password")
                    
                    if submit_recovery:
                        if verify_security_answer(st.session_state.recovery_user, answer_recovery):
                            if reset_password(st.session_state.recovery_user, new_pass_recovery):
                                st.success("Password updated successfully! Please log in now.")
                                st.session_state.forgot_password = False
                                st.session_state.forgot_step = 1
                                st.session_state.recovery_user = ""
                                time.sleep(1.5)
                                st.rerun()
                            else:
                                st.error("Failed to reset password. Try again.")
                        else:
                            st.error("Incorrect answer to the security question.")
                            
            if st.button("⬅️ Back to Login"):
                st.session_state.forgot_password = False
                st.session_state.forgot_step = 1
                st.rerun()
                
        else:
            # Login Form
            with st.form("login_form"):
                st.subheader("🔐 Secure Log In")
                username = st.text_input("Username", placeholder="e.g. saranya, rahul, john")
                password = st.text_input("Password", type="password", placeholder="••••")
                
                login_btn = st.form_submit_button("Log In", use_container_width=True)
                
                if login_btn:
                    if login(username, password):
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        
                        # Load user's default language settings
                        profile_info = get_profile(username)
                        if profile_info and profile_info.get("language"):
                            st.session_state.language = profile_info["language"]
                            
                        # Load database logs / chat history
                        history = get_chat_history(username, limit=10)
                        st.session_state.chat_history = []
                        for h in history:
                            st.session_state.chat_history.append({
                                "role": "user" if h["sender"] == "User" else "assistant",
                                "content": h["message"]
                            })
                            
                        st.success("Successfully Authenticated!")
                        time.sleep(0.5)
                        st.rerun()
                    else:
                        st.error("Invalid Username or Password.")
            
            # Forgot Password placeholder links
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔑 Forgot Password / Recovery?", key="forgot_btn"):
                st.session_state.forgot_password = True
                st.session_state.forgot_step = 1
                st.rerun()

# --- GLOBAL CHAT INTEGRATION ---
def render_chat_panel():
    st.markdown(
        """
        <div class="glass-card" style="padding: 20px; border-radius: 16px;">
            <h3 style="margin-top: 0px; display: inline-flex; align-items: center; gap: 8px;">
                🤖 AI Voice Banking Assistant
            </h3>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Display Chat Messages
    chat_container = st.container(height=380)
    with chat_container:
        if not st.session_state.chat_history:
            st.markdown(
                """
                <div style="text-align: center; color: #94a3b8; padding: 40px 10px;">
                    <p style="font-size: 1.2rem; font-weight: 500;">No chat history yet</p>
                    <p style="font-size: 0.85rem;">Ask a question like: <b>"What is my current balance?"</b> or click the voice recorder below.</p>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            for msg in st.session_state.chat_history:
                bubble_class = "chat-user" if msg["role"] == "user" else "chat-assistant"
                st.markdown(
                    f'<div class="chat-bubble {bubble_class}">{msg["content"]}</div>',
                    unsafe_allow_html=True
                )
    
    # Autoplay Audio Response if populated
    if st.session_state.audio_path and os.path.exists(st.session_state.audio_path):
        st.markdown(
            """
            <div class="voice-status-container">
                <div class="waveform">
                    <div class="bar"></div>
                    <div class="bar"></div>
                    <div class="bar"></div>
                    <div class="bar"></div>
                    <div class="bar"></div>
                </div>
                <span style="font-size: 0.85rem; font-weight: 600; color: #2563eb;">Speaking Response...</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.audio(st.session_state.audio_path, format="audio/mp3", autoplay=True)
        # Clear after render so it doesn't replay on subsequent actions
        st.session_state.audio_path = None

    # Input Fields: Chat Text Box & Microphone
    st.markdown("---")
    
    # 1. Text Input Interface
    user_query = st.chat_input("Type your banking question here...")
    
    # 2. Native HTML5 Browser Microphone input
    # st.audio_input records audio in browser and delivers to python as file upload.
    audio_file = st.audio_input("Or speak your question (records from your browser):")
    
    # Check if either input was provided
    input_received = False
    question_text = ""
    
    if user_query:
        question_text = user_query
        input_received = True
    elif audio_file:
        with st.spinner("Processing Voice Recording..."):
            # Save audio file upload
            temp_rec = f"audio/recorded_{int(time.time())}.wav"
            with open(temp_rec, "wb") as f:
                f.write(audio_file.read())
            
            # Transcription using SpeechRecognition with Gemini Audio Fallback
            recognizer = sr.Recognizer()
            try:
                with sr.AudioFile(temp_rec) as source:
                    audio_data = recognizer.record(source)
                lang_map = {"English": "en-IN", "Telugu": "te-IN", "Hindi": "hi-IN"}
                question_text = recognizer.recognize_google(
                    audio_data, 
                    language=lang_map.get(st.session_state.language, "en-IN")
                )
                input_received = True
            except Exception as e:
                # Gemini Audio Transcription API fallback
                try:
                    import google.generativeai as genai
                    genai_file = genai.upload_file(path=temp_rec)
                    model = genai.GenerativeModel("gemini-1.5-flash")
                    prompt = f"Transcribe this recording exactly. The language spoken is {st.session_state.language}. Return only the plain transcription text."
                    response = model.generate_content([genai_file, prompt])
                    question_text = response.text.strip()
                    if question_text:
                        input_received = True
                    else:
                        st.error("Could not transcribe voice. Please try typing.")
                except Exception as ex:
                    st.error(f"Speech recognition could not capture audio: {e}")
            finally:
                # Clean up local temp recording
                try:
                    os.remove(temp_rec)
                except Exception:
                    pass

    if input_received and question_text.strip():
        # Append user message to state
        st.session_state.chat_history.append({"role": "user", "content": question_text})
        
        # Save to SQLite chat logs
        save_chat_message(st.session_state.username, "User", question_text, st.session_state.language)
        
        # Trigger typing indicator / spinner
        with st.spinner("Assistant is thinking..."):
            # Kickoff the banking crew logic (orchestrates Security, Intent, DB lookup, specific agents)
            crew_response = run_banking_crew(st.session_state.username, question_text)
            
            # Fetch detailed response and voice response
            raw_ui_text = crew_response["text"]
            raw_voice_text = crew_response["voice"]
            
            # Translate text response to preferred language
            translated_ui = translate_response(raw_ui_text, st.session_state.language)
            translated_voice = translate_response(raw_voice_text, st.session_state.language)
            
            # Append assistant message to state
            st.session_state.chat_history.append({"role": "assistant", "content": translated_ui})
            
            # Save assistant message to SQLite
            save_chat_message(st.session_state.username, "Assistant", translated_ui, st.session_state.language)
            
            # Trigger Audio speak thread
            trigger_audio_playback(translated_voice, st.session_state.language)
            
        st.rerun()

# --- MAIN APP LAYOUTS (TABS) ---
def render_dashboard():
    username = st.session_state.username
    account = get_account_details(username)
    
    if not account:
        st.error("No account linked to this user profile.")
        return
        
    acc_num, bank_name, balance = account
    
    # Header Section
    st.markdown(
        f"""
        <div class="glass-card" style="padding: 20px; border-left: 5px solid #2563eb;">
            <h2 style="margin: 0px; font-weight: 800;">🏦 Welcome back to {bank_name} Digital Banking</h2>
            <p style="margin: 5px 0 0 0; color: #64748b;">Your AI Assistant is online and ready. Ask any account query via chat or voice.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Left Column: Dashboard metrics and debit card. Right Column: Voice Chat Assistant
    col_main, col_chat = st.columns([3, 2])
    
    with col_main:
        # Dashboard Cards
        metrics_col1, metrics_col2 = st.columns(2)
        with metrics_col1:
            st.markdown(
                f"""
                <div class="glass-card" style="text-align: center; padding: 20px;">
                    <p class="metric-title">Available Balance</p>
                    <p class="metric-value">₹{balance:,.2f}</p>
                </div>
                """,
                unsafe_allow_html=True
            )
        with metrics_col2:
            st.markdown(
                f"""
                <div class="glass-card" style="text-align: center; padding: 20px;">
                    <p class="metric-title">Account Holder</p>
                    <p class="metric-value" style="font-size: 1.5rem; text-transform: uppercase;">{username}</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        # Recent Transactions
        st.markdown("### 💸 Recent Activity")
        txs = get_transactions(username)
        if txs:
            import pandas as pd
            tx_data = []
            for t in txs[:4]: # Show top 4
                tx_data.append({
                    "Date": t[2],
                    "Description": t[3],
                    "Type": t[0],
                    "Amount": f"₹{t[1]:,.2f}",
                    "Status": "⚠️ Suspicious" if t[4] == "Suspicious" else "✅ Verified"
                })
            st.table(pd.DataFrame(tx_data))
        else:
            st.info("No transaction logs available.")
            
        # Quick Actions
        st.markdown("### ⚡ Quick Navigation shortcuts")
        qa_col1, qa_col2, qa_col3 = st.columns(3)
        with qa_col1:
            if st.button("🏛️ Gov Schemes Info", use_container_width=True):
                st.session_state.current_tab = "Schemes"
                st.rerun()
        with qa_col2:
            if st.button("📈 Recommended Loans", use_container_width=True):
                st.session_state.current_tab = "Loans"
                st.rerun()
        with qa_col3:
            if st.button("💰 Fixed Deposit Rates", use_container_width=True):
                st.session_state.current_tab = "FD"
                st.rerun()
                
    with col_chat:
        render_chat_panel()

def render_account_tab():
    username = st.session_state.username
    account = get_account_details(username)
    profile_info = get_profile(username)
    
    if not account:
        st.error("No account linked.")
        return
        
    acc_num, bank_name, balance = account
    
    st.subheader("💳 Secure Bank Card")
    
    col_card, col_info = st.columns([1, 1])
    
    with col_card:
        # Beautiful CSS Debit Card
        st.markdown(
            f"""
            <div class="bank-card-container">
                <div style="font-weight: bold; font-size: 1.1rem; margin-bottom: 10px; display: flex; justify-content: space-between;">
                    <span>{bank_name} Gold</span>
                    <span style="font-style: italic;">VISA</span>
                </div>
                <div class="bank-chip"></div>
                <div class="bank-number">{" ".join([acc_num[i:i+4] for i in range(0, len(acc_num), 4)]) if len(acc_num) == 9 else acc_num}</div>
                <div style="display: flex; justify-content: space-between; align-items: flex-end;">
                    <div>
                        <div class="bank-holder-label">Card Holder</div>
                        <div class="bank-holder-name">{username}</div>
                    </div>
                    <div style="text-align: right;">
                        <div class="bank-holder-label">Expiry</div>
                        <div class="bank-holder-name">12/31</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_info:
        st.markdown(
            f"""
            <div class="glass-card" style="height: 220px;">
                <h4 style="margin-top: 0px; color: #2563eb;">Account Details Summary</h4>
                <p><b>Username:</b> {username.capitalize()}</p>
                <p><b>Bank Name:</b> {bank_name}</p>
                <p><b>Account Number:</b> {acc_num}</p>
                <p><b>Status:</b> Active (Security Verification Passed)</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    st.divider()
    
    # Detailed statistics
    st.markdown("### 📊 Account Financial Statistics")
    txs = get_transactions(username)
    credits = sum([t[1] for t in txs if t[0] == "Credit"])
    debits = sum([t[1] for t in txs if t[0] == "Debit"])
    
    stat_col1, stat_col2, stat_col3 = st.columns(3)
    with stat_col1:
        st.metric("Total Credits", f"₹{credits:,.2f}")
    with stat_col2:
        st.metric("Total Debits", f"₹{debits:,.2f}")
    with stat_col3:
        st.metric("Net Flow", f"₹{(credits - debits):,.2f}")

def render_transactions_tab():
    username = st.session_state.username
    st.subheader("💸 Complete Transaction Ledger")
    
    txs = get_transactions(username)
    if txs:
        import pandas as pd
        tx_list = []
        for index, t in enumerate(txs):
            # Format rows
            tx_list.append({
                "ID": f"TXN-00{index+1}",
                "Date": t[2],
                "Type": t[0],
                "Description": t[3],
                "Amount": f"₹{t[1]:,.2f}",
                "Security Check": "Suspicious Transaction" if t[4] == "Suspicious" else "Normal Transaction"
            })
            
        df = pd.DataFrame(tx_list)
        
        # Color coding rows and rendering cleanly
        def style_rows(row):
            styles = [''] * len(row)
            if row["Security Check"] == "Suspicious Transaction":
                return ['background-color: rgba(239, 68, 68, 0.15); color: #ef4444; font-weight: bold'] * len(row)
            if row["Type"] == "Credit":
                styles[2] = 'color: #10b981; font-weight: bold'
            else:
                styles[2] = 'color: #f59e0b; font-weight: bold'
            return styles
            
        st.dataframe(df.style.apply(style_rows, axis=1), use_container_width=True)
        
        # Export Statement simulation
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("📥 Download Official Bank Statement (CSV)"):
            st.success("Download started. Verification signature attached.")
    else:
        st.info("No transaction history available.")

def render_schemes_tab():
    st.subheader("🏛️ Indian Government Financial & Banking Schemes")
    st.markdown("Rural and financial inclusion programs managed by the Ministry of Finance.")
    
    schemes = get_government_schemes()
    
    for index, s in enumerate(schemes):
        with st.expander(f"📌 {s['name']}", expanded=(index == 0)):
            st.markdown(f"**Description:** {s['description']}")
            st.markdown(f"**Eligibility Requirements:** {s['eligibility']}")
            st.markdown(f"**Direct Benefits:** {s['benefits']}")
            
            # Interactive apply query
            if st.button("🙋 Ask Voice Assistant about this scheme", key=f"scheme_q_{index}"):
                st.session_state.chat_history.append({
                    "role": "user", 
                    "content": f"Tell me more about the details and how to apply for {s['name']}."
                })
                # Auto route back to dashboard chat
                st.session_state.current_tab = "Dashboard"
                st.rerun()

def render_loans_tab():
    st.subheader("📈 Personalized Loan Recommendations")
    
    username = st.session_state.username
    balance = get_balance(username)
    
    st.markdown(
        f"""
        <div class="glass-card" style="padding: 15px; margin-bottom: 25px; border-left: 5px solid #22c55e;">
            <strong>Analysis Dashboard:</strong> Based on your account balance of <b>₹{balance:,.2f}</b>, 
            our AI Loan Advisor has screened the available products.
        </div>
        """,
        unsafe_allow_html=True
    )
    
    loans = get_loan_details()
    
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.markdown("### Available Loan Schemes")
        for index, l in enumerate(loans):
            st.markdown(
                f"""
                <div class="glass-card" style="padding: 18px;">
                    <div style="display: flex; justify-content: space-between;">
                        <h4 style="margin: 0; color: #2563eb;">{l['type']}</h4>
                        <span style="background: rgba(34, 197, 94, 0.1); color: #22c55e; padding: 2px 8px; border-radius: 20px; font-size: 0.85rem; font-weight: 600;">
                            {l['interest_rate']}% p.a.
                        </span>
                    </div>
                    <p style="margin: 8px 0; font-size: 0.9rem;">{l['description']}</p>
                    <p style="font-size: 0.85rem; color: #64748b;"><b>Max Borrowing Limit:</b> ₹{l['max_amount']:,.2f}</p>
                    <p style="font-size: 0.85rem; color: #64748b;"><b>Eligibility:</b> {l['eligibility']}</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
    with col2:
        st.markdown("### 💡 Recommended for you")
        # Custom logic: recommend personal loan for low balance, home loan for high balance, etc.
        recommended_type = "Personal Loan"
        if balance > 50000:
            recommended_type = "Home Loan"
        elif balance > 20000:
            recommended_type = "Car Loan"
            
        st.markdown(
            f"""
            <div class="glass-card" style="background: rgba(34, 197, 94, 0.05); border: 1px solid rgba(34, 197, 94, 0.3);">
                <h4 style="color: #22c55e; margin-top:0px;">🎯 Top Recommendation</h4>
                <p>Based on your profile, we recommend the <b>{recommended_type}</b>.</p>
                <p style="font-size: 0.9rem; color: #64748b;">This loan features our most competitive rates and aligns with your account activity.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Action button to trigger chat query
        if st.button("💬 Discuss Loan Options with AI Advisor"):
            st.session_state.chat_history.append({
                "role": "user", 
                "content": f"Recommend a loan for me based on my balance, and tell me the eligibility rules."
            })
            st.session_state.current_tab = "Dashboard"
            st.rerun()

def render_fd_tab():
    st.subheader("💰 Fixed Deposit (FD) Tenures & Interest Rates")
    
    fd_data = get_fd_rates()
    
    col_table, col_calc = st.columns([1, 1])
    
    with col_table:
        st.markdown("### Current FD Rates")
        import pandas as pd
        rows = []
        for f in fd_data:
            rows.append({
                "Tenure Period": f["tenure"],
                "General Citizens (% p.a.)": f"{f['general_rate']}%",
                "Senior Citizens (% p.a.)": f"{f['senior_rate']}%"
            })
        st.table(pd.DataFrame(rows))
        
    with col_calc:
        st.markdown("### 🧮 Maturity Calculator")
        with st.form("fd_calc_form"):
            deposit_amount = st.number_input("Principal Amount (₹)", min_value=1000, value=10000, step=1000)
            
            tenure_list = [f["tenure"] for f in fd_data]
            selected_tenure = st.selectbox("Tenure Duration", tenure_list)
            
            is_senior = st.checkbox("Senior Citizen Benefits")
            
            calc_btn = st.form_submit_button("Calculate Maturity Value", use_container_width=True)
            
            if calc_btn:
                # Find matching rates
                matched = next(item for item in fd_data if item["tenure"] == selected_tenure)
                rate = matched["senior_rate"] if is_senior else matched["general_rate"]
                
                # Approximate tenure in years for simple interest/yearly compound calculation
                # mapping tenure periods to years
                tenure_years_map = {
                    "7 to 45 Days": 0.05,
                    "46 to 179 Days": 0.3,
                    "180 to 210 Days": 0.5,
                    "211 Days to 1 Year": 0.8,
                    "1 Year to 2 Years": 1.5,
                    "2 Years to 3 Years": 2.5,
                    "3 Years to 5 Years": 4.0,
                    "5 Years to 10 Years": 7.5
                }
                years = tenure_years_map.get(selected_tenure, 1.0)
                
                # Calculate simple compound interest: A = P(1 + r/100)^t
                maturity_amt = deposit_amount * ((1 + (rate / 100)) ** years)
                interest_earned = maturity_amt - deposit_amount
                
                st.markdown(
                    f"""
                    <div class="glass-card" style="background: rgba(37, 99, 235, 0.05); margin-top: 15px;">
                        <h4 style="color: #2563eb; margin: 0 0 10px 0;">Maturity Summary</h4>
                        <p style="margin: 5px 0;"><b>Interest Rate:</b> {rate}% p.a.</p>
                        <p style="margin: 5px 0;"><b>Interest Earned:</b> ₹{interest_earned:,.2f}</p>
                        <p style="margin: 5px 0; font-size: 1.2rem; color: #2563eb;"><b>Maturity Amount:</b> <b>₹{maturity_amt:,.2f}</b></p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

def render_profile_tab():
    username = st.session_state.username
    prof = get_profile(username)
    
    if not prof:
        st.error("Profile not found.")
        return
        
    st.subheader("👤 Customer Profile Details")
    
    col_fields, col_pass = st.columns([1, 1])
    
    with col_fields:
        st.markdown(
            f"""
            <div class="glass-card">
                <h4 style="margin-top:0px; color:#2563eb;">Personal Information</h4>
                <p><b>Username:</b> {prof['username']}</p>
                <p><b>Registered Email:</b> {prof['email']}</p>
                <p><b>Registered Mobile:</b> {prof['phone']}</p>
                <p><b>Preselected Language:</b> {prof['language']}</p>
                <p><b>Profile Created At:</b> {prof['created_at']}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_pass:
        st.markdown("### Update Password")
        with st.form("update_pass_form"):
            current_pass = st.text_input("Current Password", type="password")
            new_pass = st.text_input("New Password", type="password")
            confirm_pass = st.text_input("Confirm New Password", type="password")
            
            submit_pass = st.form_submit_button("Update Password", use_container_width=True)
            
            if submit_pass:
                # Validate current password
                conn = sqlite3.connect("voice_bank.db")
                cursor = conn.cursor()
                cursor.execute("SELECT password FROM users WHERE username=?", (username,))
                row = cursor.fetchone()
                
                if not row or row[0] != current_pass:
                    st.error("Incorrect current password.")
                    conn.close()
                elif new_pass != confirm_pass:
                    st.error("New passwords do not match.")
                    conn.close()
                elif len(new_pass) < 4:
                    st.error("Password must be at least 4 characters long.")
                    conn.close()
                else:
                    cursor.execute("UPDATE users SET password=? WHERE username=?", (new_pass, username))
                    conn.commit()
                    conn.close()
                    st.success("Password updated successfully!")

# --- APP ROUTER ---
if not st.session_state.logged_in:
    render_login()
else:
    # Sidebar
    render_sidebar()
    
    # Render view depending on the selected tab
    tab_to_render = st.session_state.current_tab
    
    if tab_to_render == "Dashboard":
        render_dashboard()
    elif tab_to_render == "Account":
        render_account_tab()
    elif tab_to_render == "Transactions":
        render_transactions_tab()
    elif tab_to_render == "Schemes":
        render_schemes_tab()
    elif tab_to_render == "Loans":
        render_loans_tab()
    elif tab_to_render == "FD":
        render_fd_tab()
    elif tab_to_render == "Profile":
        render_profile_tab()
