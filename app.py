import streamlit as st
import analyzer
import visualization

# 1. Page Configuration
st.set_page_config(
    page_title="Emotion Analyzer",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 1.5 Bootstrapping NLTK Data with visual feedback
if "nltk_bootstrapped" not in st.session_state:
    with st.spinner("Downloading lexicon components on first run..."):
        analyzer.ensure_nltk_data()
    st.session_state.nltk_bootstrapped = True

# 2. Custom CSS Injection
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    /* Font styles */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Fixed Top-Left Header Styling */
    .fixed-header {
        position: fixed;
        top: 14px;
        left: 20px;
        z-index: 999999;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 1.45rem;
        background: linear-gradient(135deg, #1E88E5 0%, #9C27B0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.5px;
    }
    
    /* Premium Glassmorphic Cards */
    .dominant-card {
        border-radius: 18px;
        padding: 28px;
        color: white;
        text-align: center;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
        margin-bottom: 24px;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .dominant-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
    }
    .metric-card {
        border-radius: 14px;
        padding: 16px;
        background: rgba(120, 120, 120, 0.08);
        border: 1px solid rgba(120, 120, 120, 0.12);
        text-align: center;
        transition: transform 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
    }
    .stPlotlyChart {
        border-radius: 14px;
        padding: 12px 16px 0px 16px;
        background: rgba(120, 120, 120, 0.04);
        border: 1px solid rgba(120, 120, 120, 0.1);
        margin-bottom: 24px;
        overflow: hidden !important;
    }
    .stPlotlyChart > div {
        overflow: hidden !important;
    }
    
    /* Match Detail Cards */
    .matched-word-tag {
        display: inline-block;
        padding: 4px 10px;
        margin: 4px;
        border-radius: 8px;
        font-size: 0.85rem;
        font-weight: 500;
        background: rgba(120, 120, 120, 0.12);
        border: 1px solid rgba(120, 120, 120, 0.2);
    }
</style>
""", unsafe_allow_html=True)

# 3. Header Title Block
st.markdown("""
<div class="fixed-header">Emotion Analyzer</div>
""", unsafe_allow_html=True)

# 4. Interactive Sample Presets
samples = {
    "Type your own text...": "",
    "Joy & Achievement": "Today is an absolutely spectacular and marvelous day! I am overjoyed, thrilled, and incredibly happy to share that we successfully launched our project! The feedback has been outstanding, and I feel immense pride, joy, and gratitude.",
    "Intense Anger & Frustration": "This is completely outrageous! I am absolutely furious and disgusted by the terrible support we received. It is an utter disgrace and a total waste of money. I demand a full refund immediately!",
    "Fear & Anxiety": "I feel deeply terrified, anxious, and nervous as the dark storm clouds roll in. The wind is howling, the power is flickering, and I am scared of what might happen. I feel very vulnerable, helpless, and afraid.",
    "Sadness & Gloom": "I am feeling so lonely, depressed, and heartbroken since saying goodbye. It is hard to find motivation when everything feels so gloomy, sorrowful, and empty. I really miss the good times we shared.",
    "Shock & Surprise": "Wow, I am completely shocked and astonished! I never in a million years expected to win this award! It was an absolute surprise and an amazing sensation. My heart is beating so fast!"
}

# Use session state to handle input synchronization smoothly
if "input_text" not in st.session_state:
    st.session_state.input_text = ""

# Handle sample dropdown change event
def handle_sample_selection():
    selected = st.session_state.sample_selector
    if selected in samples:
        st.session_state.input_text = samples[selected]

# Grid Columns Layout (Input on Left, Results on Right)
col1, col2 = st.columns([1.1, 0.9], gap="large")

with col1:
    st.subheader("Text Analysis Input")
    
    # Dropdown selector for preset samples
    st.selectbox(
        "Try a pre-written emotion sample:",
        options=list(samples.keys()),
        key="sample_selector",
        on_change=handle_sample_selection
    )
    
    # Large Text Input Area
    input_text = st.text_area(
        "Enter English text to analyze:",
        value=st.session_state.input_text,
        height=220,
        help="Input must be in English. The analyzer matches words against EmoLex."
    )
    
    # Store current state back to session state
    st.session_state.input_text = input_text
    
    # Action Trigger Button
    analyze_clicked = st.button("Analyze Emotional Spectrum", width="stretch", type="primary")
    
    # Determine if we should perform the analysis
    should_analyze = analyze_clicked or (input_text and st.session_state.sample_selector != "Type your own text...")
    
    res = None
    if should_analyze and input_text.strip():
        # Perform NLP Analysis
        res = analyzer.analyze_emotion(input_text)
        
        # Interactive breakdown of exact matches
        if res["success"]:
            st.write("")  # Visual spacer
            with st.expander("Explore Emotion Word Matches", expanded=False):
                st.write("Below are the exact words that triggered emotion scores and their associated categories in the lexicon:")
                matched_words = res["matched_words"]
                
                if matched_words:
                    word_modifiers = res.get("word_modifiers", {})
                    for word, cats in sorted(matched_words.items()):
                        # Filter out positive/negative categories for clean presentation
                        clean_cats = [c.capitalize() for c in cats if c in analyzer.BASIC_EMOTIONS]
                        sentiment_cats = [c.capitalize() for c in cats if c not in analyzer.BASIC_EMOTIONS]
                        
                        tags_html = "".join([f'<span class="matched-word-tag">{c}</span>' for c in clean_cats])
                        if sentiment_cats:
                            tags_html += "".join([f'<span class="matched-word-tag" style="background: rgba(120,120,120,0.05); opacity: 0.6;">{c}</span>' for c in sentiment_cats])
                        
                        # Render visual indicator badges for negations or intensifiers
                        modifier_badge = ""
                        mod = word_modifiers.get(word, "normal")
                        if mod == "negated":
                            modifier_badge = '<span class="matched-word-tag" style="background: rgba(244,67,54,0.1); color: #F44336; border: 1px solid rgba(244,67,54,0.2); font-weight: 700; font-size: 0.72rem; letter-spacing: 0.5px;">NEGATED</span>'
                        elif mod == "intensified":
                            modifier_badge = '<span class="matched-word-tag" style="background: rgba(33,150,243,0.1); color: #2196F3; border: 1px solid rgba(33,150,243,0.2); font-weight: 700; font-size: 0.72rem; letter-spacing: 0.5px;">INTENSIFIED</span>'
                        
                        if modifier_badge:
                            tags_html += modifier_badge
                            
                        st.markdown(f"""
                        <div style="display: flex; align-items: center; border-bottom: 1px solid rgba(120,120,120,0.1); padding: 8px 0;">
                            <div style="width: 120px; font-weight: 600; font-size: 1.05rem; color: #1E88E5;">{word}</div>
                            <div style="flex: 1;">{tags_html}</div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("No matching emotion words in the lexicon.")

with col2:
    st.subheader("Emotion Analysis Results")
    
    if res is not None:
        if res["success"]:
            # Render Metrics Row
            total_w = res["total_words"]
            matched_w = res["matched_words_count"]
            coverage = (matched_w / total_w * 100) if total_w > 0 else 0
            
            st.markdown(f"""
            <div style="display: flex; gap: 14px; margin-bottom: 24px; justify-content: space-between;">
                <div class="metric-card" style="flex: 1;">
                    <div style="font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; opacity: 0.7;">Total Tokens</div>
                    <div style="font-size: 1.6rem; font-weight: 700; margin-top: 4px; color: #2196F3;">{total_w}</div>
                </div>
                <div class="metric-card" style="flex: 1;">
                    <div style="font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; opacity: 0.7;">Matched Words</div>
                    <div style="font-size: 1.6rem; font-weight: 700; margin-top: 4px; color: #4CAF50;">{matched_w}</div>
                </div>
                <div class="metric-card" style="flex: 1;">
                    <div style="font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; opacity: 0.7;">Lexicon Match Rate</div>
                    <div style="font-size: 1.6rem; font-weight: 700; margin-top: 4px; color: #FF9800;">{coverage:.1f}%</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Render Dominant Emotion Card
            dominant_emotions = res["dominant_emotions"]
            percentages = res["percentages"]
            
            # Helper to draw dominant emotion glass card
            gradients = {
                "joy": "linear-gradient(135deg, #FFB300, #FFC107)",
                "trust": "linear-gradient(135deg, #0097A7, #00BCD4)",
                "fear": "linear-gradient(135deg, #7B1FA2, #9C27B0)",
                "surprise": "linear-gradient(135deg, #E64A19, #FF5722)",
                "sadness": "linear-gradient(135deg, #1976D2, #2196F3)",
                "disgust": "linear-gradient(135deg, #388E3C, #4CAF50)",
                "anger": "linear-gradient(135deg, #D32F2F, #F44336)",
                "anticipation": "linear-gradient(135deg, #F57C00, #FF9800)"
            }
            
            if len(dominant_emotions) == 1:
                emo = dominant_emotions[0]
                grad = gradients.get(emo, "linear-gradient(135deg, #607D8B, #90A4AE)")
                score = percentages.get(emo, 0.0)
                
                st.markdown(f"""
                <div class="dominant-card" style="background: {grad};">
                    <div style="font-size: 0.9rem; font-weight: 500; text-transform: uppercase; letter-spacing: 2px; opacity: 0.85; margin-bottom: 8px;">Dominant Emotion</div>
                    <div style="font-size: 2.2rem; font-weight: 700; margin: 4px 0; letter-spacing: 0.5px;">{emo.capitalize()}</div>
                    <div style="font-size: 1.15rem; font-weight: 600; opacity: 0.9;">{score:.1f}% Match Share</div>
                </div>
                """, unsafe_allow_html=True)
            elif len(dominant_emotions) > 1:
                # It's a tie
                grad = "linear-gradient(135deg, #455A64, #607D8B)"
                names_str = " & ".join([e.capitalize() for e in dominant_emotions])
                score = percentages.get(dominant_emotions[0], 0.0)
                
                st.markdown(f"""
                <div class="dominant-card" style="background: {grad};">
                    <div style="font-size: 0.9rem; font-weight: 500; text-transform: uppercase; letter-spacing: 2px; opacity: 0.85; margin-bottom: 8px;">Dominant Emotions (Tie)</div>
                    <div style="font-size: 1.8rem; font-weight: 700; margin: 4px 0; letter-spacing: 0.5px;">{names_str}</div>
                    <div style="font-size: 1.15rem; font-weight: 600; opacity: 0.9;">{score:.1f}% Match Share</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                # No basic emotions dominant (Neutral/Balanced or purely valence-based matches)
                grad = "linear-gradient(135deg, #37474F, #455A64)"
                st.markdown(f"""
                <div class="dominant-card" style="background: {grad};">
                    <div style="font-size: 0.9rem; font-weight: 500; text-transform: uppercase; letter-spacing: 2px; opacity: 0.85; margin-bottom: 8px;">Dominant Emotion</div>
                    <div style="font-size: 1.8rem; font-weight: 700; margin: 4px 0; letter-spacing: 0.5px;">Neutral / Balanced</div>
                    <div style="font-size: 1.05rem; font-weight: 500; opacity: 0.9;">No basic Plutchik emotions active</div>
                </div>
                """, unsafe_allow_html=True)
                
            # Render Sentiment Polarity Meter (Positive vs. Negative)
            pos_w = res["pos_count"]
            neg_w = res["neg_count"]
            total_valence = pos_w + neg_w
            
            if total_valence > 0:
                pos_pct = (pos_w / total_valence) * 100.0
                neg_pct = (neg_w / total_valence) * 100.0
                
                st.markdown(f"""
                <div style="margin-bottom: 28px; padding: 20px; background: rgba(120, 120, 120, 0.05); border: 1px solid rgba(120, 120, 120, 0.1); border-radius: 14px;">
                    <div style="display: flex; justify-content: space-between; font-size: 0.85rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 8px;">
                        <span style="color: #4CAF50;">Positive Sentiment ({pos_w} {"word" if pos_w == 1 else "words"})</span>
                        <span style="color: #F44336;">Negative Sentiment ({neg_w} {"word" if neg_w == 1 else "words"})</span>
                    </div>
                    <div style="display: flex; height: 10px; border-radius: 5px; overflow: hidden; background: rgba(120, 120, 120, 0.15);">
                        <div style="width: {pos_pct}%; background: #4CAF50;"></div>
                        <div style="width: {neg_pct}%; background: #F44336;"></div>
                    </div>
                    <div style="display: flex; justify-content: space-between; font-size: 0.8rem; font-weight: 500; opacity: 0.7; margin-top: 6px;">
                        <span>{pos_pct:.1f}%</span>
                        <span>{neg_pct:.1f}%</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style="margin-bottom: 28px; padding: 16px; background: rgba(120, 120, 120, 0.05); border: 1px dashed rgba(120, 120, 120, 0.15); border-radius: 14px; text-align: center; font-size: 0.9rem; opacity: 0.7;">
                    No positive or negative words matched in the lexicon.
                </div>
                """, unsafe_allow_html=True)
                
            # Plotly Percentage Chart
            fig = visualization.create_emotion_chart(percentages, text_color="rgba(120, 120, 120, 0.9)")
            st.plotly_chart(fig, width='stretch', config={"displayModeBar": False})
        else:
            # Matches were positive/negative only or zero matching words
            st.warning("No emotional words (Joy, Sadness, Anger, Fear, Surprise, Disgust, Trust, Anticipation) detected in this text.")
            st.info("Lexicons require exact dictionary matches. Try using stronger emotional descriptors or selecting one of our presets above!")
    else:
        # Prompting user state (Empty State Dashboard)
        st.markdown("""
        <div style="text-align: center; padding: 3rem 1.5rem; border: 2px dashed rgba(120,120,120,0.2); border-radius: 18px; margin-top: 10px;">
            <div style="font-size: 1.3rem; font-weight: 600; opacity: 0.85; margin-bottom: 6px;">Ready for Analysis</div>
            <div style="font-size: 0.95rem; opacity: 0.6; max-width: 320px; margin: 0 auto 18px auto;">
                Enter text on the left panel or choose one of the emotion presets.
            </div>
        </div>
        """, unsafe_allow_html=True)

# 5. Footer Information
st.markdown("""
<div style="text-align: center; margin-top: 4rem; padding-top: 1.5rem; border-top: 1px solid rgba(120, 120, 120, 0.15); opacity: 0.6; font-size: 0.85rem;">
    Powered by Streamlit & EmoLex (NRC Emotion Lexicon) • Fully Offline capable
</div>
""", unsafe_allow_html=True)
