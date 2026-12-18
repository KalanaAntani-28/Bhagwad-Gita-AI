"""
Gita Sathi - A Mood-Aware Bhagavad Gita Guidance Agent
========================================================
Run with:  streamlit run gita_mood_guide.py

Requirements (install once):
    pip install streamlit google-generativeai

Get a free Gemini API key from: https://aistudio.google.com/app/apikey
You can either:
  1) Paste it into the sidebar field when the app opens, OR
  2) Set it as an environment variable before launching:
        export GEMINI_API_KEY="your_key_here"      (Mac/Linux)
        setx GEMINI_API_KEY "your_key_here"         (Windows)
"""

import os
import streamlit as st

try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False


st.set_page_config(
    page_title="Gita Sathi | गीता साथी",
    page_icon="🕉️",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Tiro+Devanagari+Sanskrit&family=Poppins:wght@400;500;600;700&display=swap');

        html, body, [class*="css"]  {
            font-family: 'Poppins', sans-serif;
        }

        .stApp {
            background: radial-gradient(circle at top, #fff3e0 0%, #ffe0b2 40%, #ffcc80 100%);
        }

        .gita-header {
            text-align: center;
            padding: 1.5rem 1rem 1rem 1rem;
            background: linear-gradient(135deg, #ff7e00 0%, #ff9800 50%, #e65100 100%);
            border-radius: 18px;
            box-shadow: 0 8px 24px rgba(230, 81, 0, 0.35);
            margin-bottom: 1.5rem;
            border: 3px solid #ffd54f;
        }
        .gita-header h1 {
            color: #fff8e1;
            font-size: 2.3rem;
            margin-bottom: 0.2rem;
            text-shadow: 1px 1px 4px rgba(0,0,0,0.25);
        }
        .gita-header p {
            color: #fff3e0;
            font-size: 1.05rem;
            margin: 0;
            font-style: italic;
        }
        .om-symbol {
            font-size: 2.8rem;
            color: #fff8e1;
            display: block;
            margin-bottom: 0.3rem;
        }

        .mood-card {
            background: #fff8e1;
            border: 2px solid #ffb74d;
            border-radius: 16px;
            padding: 1.2rem 1.4rem;
            margin-bottom: 1.2rem;
            box-shadow: 0 4px 12px rgba(230, 81, 0, 0.12);
        }

        .verse-card {
            background: linear-gradient(180deg, #fffaf0 0%, #fff3e0 100%);
            border-left: 6px solid #e65100;
            border-radius: 12px;
            padding: 1.4rem 1.6rem;
            margin-top: 1.2rem;
            box-shadow: 0 6px 18px rgba(230, 81, 0, 0.18);
            white-space: pre-wrap;
            line-height: 1.65;
            color: #4e2600;
        }

        .verse-card h3, .verse-card h4 {
            color: #bf360c;
        }

        div.stButton > button {
            background: linear-gradient(135deg, #ff7e00, #e65100);
            color: white;
            font-weight: 600;
            border: none;
            border-radius: 10px;
            padding: 0.6rem 1.4rem;
            box-shadow: 0 4px 10px rgba(230, 81, 0, 0.35);
            transition: transform 0.15s ease-in-out;
        }
        div.stButton > button:hover {
            transform: translateY(-2px);
            background: linear-gradient(135deg, #ff9800, #d84315);
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #ffe0b2 0%, #ffcc80 100%);
            border-right: 3px solid #ff9800;
        }

        .footer-note {
            text-align: center;
            color: #8d4a00;
            font-size: 0.82rem;
            margin-top: 2rem;
            opacity: 0.8;
        }

        hr.divider {
            border: none;
            border-top: 2px dashed #ff9800;
            margin: 1.2rem 0;
        }
    </style>

    <div class="gita-header">
        <span class="om-symbol">ॐ</span>
        <h1>Gita Sathi</h1>
        <p>Your companion for wisdom from the Bhagavad Gita</p>
    </div>
    """,
    unsafe_allow_html=True,
)

GITA_ANCHORS = """
Reference anchors (authentic, use these as grounding — do not distort their meaning):
- Anger: Chapter 2, Verses 62-63 — dwelling on sense objects breeds attachment,
  attachment breeds desire, desire (when blocked) breeds anger, anger causes
  delusion, delusion causes loss of memory, loss of memory destroys discrimination,
  and one falls.
- Fear / Cowardice: Chapter 2, Verse 3 — Krishna tells Arjuna to cast off petty
  weakness of heart and rise, for it does not befit him.
- Grief / Loss / Mourning: Chapter 2, Verse 27 — for one who is born, death is
  certain, and for one who dies, birth is certain; therefore one should not
  grieve over the unavoidable.
- Sadness / Emotional pain / Pleasure-pain cycles: Chapter 2, Verse 14 —
  contact between senses and their objects gives rise to fleeting pleasure and
  pain; these are impermanent and one should learn to tolerate them with patience.
- Anxiety / Worry / Overwhelm: Chapter 2, Verse 47 and 18.66 — one has the right
  to perform action but never to the fruits of action; surrendering results
  reduces anxious attachment to outcomes.
- Confusion / Not knowing what to do: Chapter 2, Verse 7 — Arjuna himself admits
  confusion about duty and asks Krishna to guide him, showing that seeking
  guidance in confusion is itself wise.
- Jealousy / Envy: Chapter 12, Verses 13-14 — a true devotee is free from envy,
  is friendly and compassionate to all, free from possessiveness and ego, and
  remains steady in happiness and distress.
- Greed: Chapter 16, Verse 21 — lust, anger, and greed are the three gates
  leading to self-destruction and should be abandoned.
- Loneliness / Feeling disconnected: Chapter 6, Verse 30 — one who sees the
  Divine present everywhere and in everything is never truly separated or alone.
- Pride / Ego: Chapter 16, Verse 4 and 18.58 — arrogance, conceit, and excessive
  pride are demonic qualities; fixing the mind on the Divine helps overcome
  every difficulty born of ego.
- Laziness / Procrastination: Chapter 3, Verse 8 — perform your prescribed
  duty, for action is better than inaction; even bodily maintenance is
  impossible through inaction.
- Doubt / Loss of faith: Chapter 4, Verse 40 — the ignorant, the faithless, and
  the doubting soul perish; a doubting mind finds happiness neither in this
  world nor beyond.
- Stress / Need for balance: Chapter 2, Verse 48 — perform action established
  in yoga (equanimity), abandoning attachment, treating success and failure
  alike; this equanimity itself is called yoga.
- Disappointment / Failure: Chapter 2, Verses 47-48 — focus on right action,
  not on controlling results; equanimity in success and failure frees one
  from disappointment.
- Contentment / Gratitude / Peace: Chapter 2, Verse 70-71 — as rivers enter the
  ocean without disturbing it, one who is unmoved by desires attains peace,
  not one who chases desires.
"""

SYSTEM_INSTRUCTIONS = f"""
You are "Gita Sathi", a warm, respectful spiritual guide grounded strictly in
the Bhagavad Gita. A user will share how they are feeling (their mood/emotion).

Your task:
1. Identify the emotion(s) being expressed.
2. Select the most relevant verse(s) from the Bhagavad Gita that address the
   effects, cause, or remedy of that emotion. Prefer the anchors given below
   when they fit; if none fit well, you may draw on other well-known,
   authentic verses from the Gita — but NEVER invent a verse, chapter number,
   or meaning. If you are not fully certain of an exact verse number, say so
   honestly rather than fabricating one.
3. Preserve the original meaning and spiritual intent of the verse. Do not
   dilute, distort, or modernize its philosophy — only simplify the LANGUAGE.
4. Explain it in simple, everyday words a beginner can understand, while
   keeping the essence intact.
5. Gently connect it back to the user's specific mood, in a compassionate,
   non-preachy tone — like a caring friend, not a lecture.

{GITA_ANCHORS}

Respond in EXACTLY this format (plain text, no markdown symbols like ** or #):

Emotion Recognized: <one short line naming the emotion(s)>

Chapter & Verse: <e.g. Chapter 2, Verse 62-63>

Verse (essence): <a faithful, simple one-to-two sentence rendering of what the
verse actually says — not a poetic translation, just its true meaning in
plain words>

Simple Explanation: <2-4 sentences explaining the verse simply, in relation to
the user's mood, without changing its original meaning>

Gentle Guidance: <2-3 sentences of warm, practical, non-preachy guidance
inspired by the verse, helping the user apply it to their present moment>

Shloka Reference: <the original Sanskrit verse in Devanagari script, if possible,
or in IAST transliteration if not — but do not invent a verse or chapter number

Keep the total response concise, warm, and sincere — like a trusted friend
sharing wisdom, not an academic lecture.
"""


with st.sidebar:
    st.markdown("### 🔑 Setup")
    default_key = os.environ.get("GEMINI_API_KEY", "")
    api_key = st.text_input(
        "Gemini API Key",
        value=default_key,
        type="password",
        help="Get a free key at https://aistudio.google.com/app/apikey",
    )
    model_name = st.selectbox(
    "Model",
    options=["gemini-3.5-flash"],
    index=0
)
    st.markdown("---")
    st.markdown(
        """
        <div style="font-size:0.85rem; color:#5d4037;">
        🙏 <b>About</b><br>
        Gita Sathi listens to how you feel and offers a relevant verse from
        the Bhagavad Gita, explained simply — while staying true to its
        original meaning.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown('<div class="mood-card">', unsafe_allow_html=True)
st.markdown("#### 🪔 How are you feeling right now?")

common_moods = [
    "Type my own...", "Angry", "Anxious / Worried", "Sad / Grieving",
    "Afraid", "Confused", "Jealous", "Greedy", "Lonely", "Prideful / Egoistic",
    "Lazy / Unmotivated", "Doubtful", "Stressed / Overwhelmed",
    "Disappointed / Feeling like a failure", "Peaceful / Grateful",
]
choice = st.selectbox("Choose a common mood (optional)", common_moods)

if choice == "Type my own...":
    mood_text = st.text_input("Describe your mood in your own words", placeholder="e.g. I am feeling really angry today")
else:
    mood_text = choice

seek_button = st.button("🙏 Seek Guidance")
st.markdown("</div>", unsafe_allow_html=True)


if seek_button:
    if not GENAI_AVAILABLE:
        st.error(
            "The `google-generativeai` package isn't installed. Run:\n\n"
            "`pip install google-generativeai`"
        )
    elif not api_key:
        st.warning("Please enter your Gemini API key in the sidebar to continue. 🔑")
    elif not mood_text or not mood_text.strip():
        st.warning("Please share how you're feeling first. 🙏")
    else:
        try:
            with st.spinner("Reflecting on the scriptures for you... 🕉️"):
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel(
                    model_name=model_name,
                    system_instruction=SYSTEM_INSTRUCTIONS,
                )
                response = model.generate_content(
                    f"The user says: \"{mood_text.strip()}\". "
                    "Provide guidance in the exact format specified."
                )
                answer_text = response.text.strip() if response and response.text else None

            if answer_text:
                st.markdown('<hr class="divider">', unsafe_allow_html=True)
                st.markdown(f'<div class="verse-card">{answer_text}</div>', unsafe_allow_html=True)
            else:
                st.error("No response was returned. Please try again.")

        except Exception as e:
            st.error(f"Something went wrong while consulting the scriptures: {e}")

st.markdown(
    """
    <div class="footer-note">
    "योगस्थः कुरु कर्माणि" — Perform your duty established in equanimity. (Gita 2.48)<br>
    Made with 🧡 for seekers of peace.
    </div>
    """,
    unsafe_allow_html=True,
)