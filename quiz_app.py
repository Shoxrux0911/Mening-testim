import streamlit as st
import pandas as pd
import random

# Page config
st.set_page_config(page_title="Test Dasturi", page_icon="📝", layout="centered")

# Custom CSS for aesthetics
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 3em;
    }
    .question-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border-left: 5px solid #4CAF50;
    }
    .question-text {
        font-size: 1.2em;
        font-weight: bold;
        color: #1f1f1f;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    try:
        # Load the excel file
        file_path = 'Test savollar.xlsx'
        df = pd.read_excel(file_path)
        # Normalize column names just in case
        df.columns = [c.strip() for c in df.columns]
        return df
    except Exception as e:
        st.error(f"Faylni o'qishda xatolik: {e}")
        return pd.DataFrame()

df = load_data()

if df.empty:
    st.stop()

# Initialize Session State
if 'current_idx' not in st.session_state:
    st.session_state.current_idx = 0
if 'user_answers' not in st.session_state:
    st.session_state.user_answers = {} # {index: selected_option_text}
if 'exam_finished' not in st.session_state:
    st.session_state.exam_finished = False

# Sidebar
st.sidebar.header("📋 Test Menyusi")
mode = st.sidebar.radio("Rejimni tanlang:", ["Mashq qilish (O'rgatuvchi)", "Imtihon (Sinov)"])

total_questions = len(df)
success_count = 0

# Calculate Score for Sidebar
if st.session_state.user_answers:
    for idx, answer in st.session_state.user_answers.items():
        correct_answer = str(df.iloc[idx]['TO`GRI JAVOB']).strip()
        if str(answer).strip() == correct_answer:
            success_count += 1

st.sidebar.markdown(f"**Jami savollar:** {total_questions}")
if mode == "Mashq qilish (O'rgatuvchi)":
    st.sidebar.markdown(f"**To'g'ri javoblar:** {success_count}")
    st.sidebar.progress(success_count / total_questions if total_questions > 0 else 0)
    
    # Add a Reset/Finish button in Practice mode sidebar
    if st.sidebar.button("Natijalarni tozalash / Qayta boshlash"):
        st.session_state.user_answers = {}
        st.session_state.current_idx = 0
        st.rerun()

# Navigation
col_nav1, col_nav2, col_nav3 = st.columns([1, 2, 1])

# Logic to move between questions
def next_question():
    if st.session_state.current_idx < total_questions - 1:
        st.session_state.current_idx += 1

def prev_question():
    if st.session_state.current_idx > 0:
        st.session_state.current_idx -= 1

# Current Question Data
current_idx = st.session_state.current_idx
row = df.iloc[current_idx]
question = row['SAVOL']
options = [row['JAVOB A'], row['JAVOB B'], row['JAVOB C'], row['JAVOB D']]
# Filter out NaNs
options = [opt for opt in options if pd.notna(opt)]
correct_answer = str(row['TO`GRI JAVOB']).strip()

# SHUFFLE OPTIONS RANDOMLY (Consistent per question)
# We use the index as a seed so the shuffle remains same if user navigates back/forth
rng = random.Random(current_idx)
rng.shuffle(options)

# --- UI DISPLAY ---
st.markdown(f"<div class='question-card'><div class='question-text'>{current_idx + 1}-savol: {question}</div></div>", unsafe_allow_html=True)

# Selection
# We use a key based on index so it resets/persists correctly
selected_opt = st.radio(
    "Variantni tanlang:", 
    options, 
    key=f"q_{current_idx}", 
    index=None,
    disabled=st.session_state.exam_finished
)

# Logic when an option is selected
if selected_opt:
    st.session_state.user_answers[current_idx] = selected_opt

# FEEDBACK DISPLAY
if mode == "Mashq qilish (O'rgatuvchi)" and selected_opt:
    if str(selected_opt).strip() == correct_answer:
        st.success("✅ To'g'ri javob!")
    else:
        st.error("❌ Noto'g'ri javob!")
        st.info(f"To'g'ri javob: {correct_answer}")

elif mode == "Imtihon (Sinov)" and st.session_state.exam_finished:
    if str(st.session_state.user_answers.get(current_idx, "")).strip() == correct_answer:
        st.success("✅ Siz to'g'ri belgiladingiz")
    else:
        st.error("❌ Sizning javobingiz noto'g'ri edi")
        st.info(f"To'g'ri javob: {correct_answer}")

# Navigation Buttons
c1, c2, c3 = st.columns([1, 1, 1])
with c1:
    if st.button("⬅️ Oldingi"):
        prev_question()
        st.rerun()
with c3:
    if st.button("Keyingi ➡️"):
        next_question()
        st.rerun()

# Finish Exam Button
if mode == "Imtihon (Sinov)" and not st.session_state.exam_finished:
    st.markdown("---")
    if st.button("Imtihonni yakunlash va Natijani ko'rish", type="primary"):
        st.session_state.exam_finished = True
        st.rerun()

# Results Summary (Only if Exam Finished)
if st.session_state.exam_finished and mode == "Imtihon (Sinov)":
    st.markdown("### 📊 Imtihon Natijalari")
    st.write(f"Siz {total_questions} ta savoldan {success_count} tasiga to'g'ri javob berdingiz.")
    score_percentage = (success_count / total_questions) * 100
    st.progress(score_percentage / 100)
    st.metric("Foiz", f"{score_percentage:.1f}%")
    if st.button("Qayta topshirish"):
        st.session_state.user_answers = {}
        st.session_state.exam_finished = False
        st.session_state.current_idx = 0
        st.rerun()
