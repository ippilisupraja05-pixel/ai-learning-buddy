import streamlit as st
import google.generativeai as genai
import json
import random

# Configure Gemini API securely in the background
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
model = genai.GenerativeModel('gemini-2.5-flash')

st.set_page_config(page_title='AI Learning Buddy', page_icon='🎓', layout='centered')

# Custom Dark Suite Theme CSS Overrides
st.markdown('''<style>
    .stApp { background-color: #0F172A !important; color: #F1F5F9 !important; }
    .dashboard-banner { background: linear-gradient(135deg, #1E1B4B 0%, #311042 100%); padding: 25px; border-radius: 12px; text-align: center; border: 1px solid #10B981; margin-bottom: 20px; box-shadow: 0 0 15px rgba(16, 185, 129, 0.2); }
    .main-title { font-size: 34px !important; font-weight: 800 !important; color: #10B981 !important; margin: 0px !important; letter-spacing: 1px; text-transform: uppercase; }
    .motivation-container { background: rgba(56, 189, 248, 0.1); border: 1px solid #38BDF8; padding: 15px; border-radius: 8px; text-align: center; margin-bottom: 30px; font-style: italic; color: #38BDF8 !important; font-size: 15px; font-weight: 500; }
    label, .stMarkdown p { color: #E2E8F0 !important; font-weight: 600 !important; }
    div[data-testid='stRadio'] label, div[data-testid='stRadio'] label p { color: #F8FAFC !important; font-size: 16px !important; font-weight: 500 !important; }
    .ai-response-box { background-color: #1E293B; border-left: 5px solid #10B981; padding: 20px; border-radius: 6px; color: #F8FAFC !important; font-size: 16px; line-height: 1.6; margin-top: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.2); }
    .quiz-header { color: #38BDF8; font-size: 24px; font-weight: 700; margin-top: 25px; padding-bottom: 5px; border-bottom: 3px solid #38BDF8; }
    .question-box { background-color: #1E293B; padding: 18px; border-left: 6px solid #38BDF8; border-radius: 6px; margin-top: 15px; font-size: 16px; color: #F8FAFC; }
    div.stButton > button:first-child { background-color: #10B981 !important; color: #FFFFFF !important; font-size: 16px !important; font-weight: 700 !important; border: none !important; border-radius: 6px !important; padding: 10px 20px !important; box-shadow: 0 4px 10px rgba(16, 185, 129, 0.3) !important; transition: all 0.3s ease !important; }
    div.stButton > button:first-child:hover { background-color: #059669 !important; transform: translateY(-1px) !important; }
</style>''', unsafe_allow_html=True)

st.markdown('<div class="dashboard-banner"><div class="main-title">AI LEARNING BUDDY 🎓</div></div>', unsafe_allow_html=True)

quotes = [
    '💡 "The beautiful thing about learning is that no one can take it away from you." — B.B. King',
    '🚀 "Success is the sum of small efforts, repeated day in and day out." — Robert Collier',
    '🧠 "Live as if you were to die tomorrow. Learn as if you were to live forever." — Mahatma Gandhi'
]
st.markdown(f'<div class="motivation-container">{random.choice(quotes)}</div>', unsafe_allow_html=True)

topic = st.text_input('📝 Enter a Topic', value='', autocomplete='off', placeholder='Type a concept...')
option = st.selectbox('🎯 Choose Activity', ['Explain Concept', 'Real-Life Example', 'Generate Quiz', 'Ask Anything'])

user_question = ''
if option == 'Ask Anything':
    user_question = st.text_input('💡 Ask your specific question here:')

if st.button('🚀 Run AI Module', use_container_width=True):
    if topic == '':
        st.warning('Please enter a topic to begin.')
    else:
        try:
            if 'quiz_data' in st.session_state: del st.session_state['quiz_data']
            if option == 'Explain Concept':
                prompt = f'Explain {topic} in simple language for an absolute beginner.'
                response = model.generate_content(prompt)
                st.markdown(f'<div class="ai-response-box">{response.text}</div>', unsafe_allow_html=True)
            elif option == 'Real-Life Example':
                prompt = f'Give one clear, simple real-life example of {topic} showing how it works.'
                response = model.generate_content(prompt)
                st.markdown(f'<div class="ai-response-box">{response.text}</div>', unsafe_allow_html=True)
            elif option == 'Generate Quiz':
                prompt = f"Create exactly 5 MCQs on '{topic}'. Return ONLY a valid JSON array. keys: 'question', 'options', 'correct', 'explanation'."
                response = model.generate_content(prompt)
                clean_text = response.text.strip().replace('```json', '').replace('```', '')
                st.session_state['quiz_data'] = json.loads(clean_text)
                st.session_state['quiz_topic'] = topic
            else:
                prompt = f"Regarding '{topic}': {user_question}" if user_question else f"Tell me more about {topic}."
                response = model.generate_content(prompt)
                st.markdown(f'<div class="ai-response-box">{response.text}</div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f'System Error: {str(e)}')

if option == 'Generate Quiz' and 'quiz_data' in st.session_state and st.session_state.get('quiz_topic') == topic:
    st.markdown(f'<div class="quiz-header">📝 Interactive Practice: {topic.title()}</div>', unsafe_allow_html=True)
    for idx, item in enumerate(st.session_state['quiz_data']):
        st.markdown(f'<div class="question-box">Question {idx+1}: {item["question"]}</div>', unsafe_allow_html=True)
        user_choice = st.radio('Answer:', item['options'], key=f'q_{idx}', index=None, label_visibility='collapsed')
        if user_choice:
            if user_choice == item['correct'] or item['correct'] in user_choice:
                st.success('🎉 Correct Answer!')
            else:
                st.error(f"❌ Incorrect. The correct answer is: {item['correct']}")
            with st.expander('💡 View Solution & Explanation'):
                st.markdown(f"<div style='color:#E2E8F0; padding:5px;'>{item['explanation']}</div>", unsafe_allow_html=True)
