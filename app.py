"""O/L Maths Worksheet Agent: writes a worksheet, then checks its own answers."""
import streamlit as st
from google import genai

MODEL = "gemini-3.5-flash-lite"  # change here if Google retires this model
FREE_LIMIT = 3  # worksheets per browser session

st.set_page_config(page_title="O/L Maths Worksheet Agent")
st.title("O/L Maths Worksheet Agent")
st.caption("For teachers and tutors aged 18+. Check every answer before using it in class. "
           "Do not enter personal or student information.")


def ask(prompt: str) -> str:
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    reply = client.models.generate_content(model=MODEL, contents=prompt)
    if not reply.text:
        raise RuntimeError("The model returned an empty answer.")
    return reply.text


adult = st.checkbox("I am a teacher or tutor aged 18 or over")
topic = st.selectbox("Topic", ["Algebra", "Geometry", "Trigonometry", "Sets and probability",
                               "Statistics", "Percentages and interest", "Mensuration"])
language = st.selectbox("Language", ["Tamil", "Sinhala", "English"])
level = st.radio("Difficulty", ["Easy", "Medium", "Hard"], horizontal=True)
count = st.slider("Number of questions", 3, 10, 5)

st.session_state.setdefault("used", 0)

if st.button("Make worksheet", disabled=not adult):
    if st.session_state.used >= FREE_LIMIT:
        st.warning("You have used your free worksheets for this session.")
        st.stop()
    try:
        with st.spinner("Writing questions..."):
            draft = ask(
                f"Write {count} {level.lower()} {topic} questions for the Sri Lankan G.C.E. O/L "
                f"mathematics level, in {language}. Make original questions. After all the "
                "questions, give an answer key with short working."
            )
        with st.spinner("Checking the answers..."):
            final = ask(
                "Solve each question in this worksheet again from scratch. Fix any wrong answer "
                "or unclear question. Return only the corrected worksheet and answer key, "
                f"in {language}.\n\n{draft}"
            )
    except Exception as error:
        st.error(f"Could not make the worksheet. Try again in a minute. ({type(error).__name__})")
    else:
        st.session_state.used += 1
        st.session_state.sheet = final

if "sheet" in st.session_state:
    st.markdown(st.session_state.sheet)
    st.download_button("Download", st.session_state.sheet, "worksheet.txt")
