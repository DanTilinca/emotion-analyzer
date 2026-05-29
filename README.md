# Emotion Analyzer

A modern, local, and private web application built using **Streamlit** to extract and visualize core human emotions from English text. 

Unlike heavy machine learning models, this application uses a highly optimized, rule-based **lexicon approach** (powered by the NRC Emotion Lexicon - EmoLex and NRCLex) coupled with context-aware linguistic intelligence to deliver lightning-fast, transparent, and offline sentiment analysis.

## Key Features

### Advanced NLP Intelligence (Rule-Based)
* **Contraction Expansion**: Pre-processes raw input to expand short-forms (e.g., `"don't"` -> `"do not"`, `"i'm"` -> `"i am"`) to fully preserve negative particles and subject nouns before tokenization.
* **Contextual Negation Window**: Looks back up to 2 positions for each matched word. If a negation is detected (e.g., `"not sad"`, `"no fear"`):
  * The matched Plutchik basic emotion is **omitted** to avoid false positives.
  * The sentiment valence is **inverted** (Positive matches contribute to Negative sentiment, and vice versa).
* **Adverbial Intensifier Boosting**: Recognizes emotional boosters (e.g., `"deeply"`, `"extremely"`, `"incredibly"`) and applies a **double scoring weight (`+2` instead of `+1`)** to the matched emotion and valence.
* **100% Private & Offline**: Works entirely local. No API keys, no network calls, and no data tracking.

### Premium Visual Analytics Dashboard
* **Branded Fixed Header**: Minimalist gradient "Emotion Analyzer" logo fixed at the top-left of the viewport.
* **Dominant Emotion Card**: Displays the single leading emotion, multiple emotions (in case of a tie), or shifts into a slate-colored **`Neutral / Balanced`** card when no basic Plutchik emotions are active.
* **Sentiment Polarity Meter**: A modern, dual progress bar visualizing the positive (green) and negative (red) word valence ratios.
* **Bordered Plotly Horizontal Chart**: A clean, glassmorphic card enclosing a horizontal bar chart of the 8 Plutchik emotions with bold labels centered beautifully *inside* the colored bars.
* **Interactive Word Explorer**: A detailed panel decorated with dynamic, color-coded **`NEGATED`** (red) and **`INTENSIFIED`** (blue) badges revealing exactly how the rule-based NLP engine parsed each matched word.

### Performance & Portability
* **Lazy Initialization**: Resource-heavy packages (like NRCLex and WordNet Lemmatizer) are loaded lazily on demand.
* **Visual Bootstrapper**: If launching on a brand new machine, standard NLTK assets are downloaded dynamically inside a non-blocking Streamlit spinner (`"Downloading lexicon components on first run..."`).
* **Session Cache**: Incorporates an `lru_cache` for lemmas to speed up analysis of repetitive inputs.

## Project Structure

```
emotion-analyzer/
│
├── app.py              # Main Streamlit web application & Custom CSS Layout
├── analyzer.py         # Advanced NLP analyzer, contraction mapping & scoring rules
├── visualization.py    # Custom Plotly horizontal bar chart generator
├── requirements.txt    # Frozen, tested versions of required dependencies
└── .gitignore          # Rules for Git to ignore junk and virtual environments
```

## Setup & Installation

Follow these quick steps to get the Emotion Analyzer up and running on any computer.

### 1. Clone the Repository
```bash
git clone https://github.com/DanTilinca/emotion-analyzer
cd emotion-analyzer
```

### 2. Create and Activate a Virtual Environment (Recommended)
**On Windows:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Installs Streamlit, Plotly, NLTK, and NRCLex:
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
streamlit run app.py
```
A browser window will open automatically at `http://localhost:8501`.

## How It Works under the Hood

1. **Pre-Processing**: The input text contractions are expanded (e.g., `"won't"` -> `"will not"`).
2. **Tokenization**: Converting text to lowercase and splitting into alphabetical word tokens.
3. **POS-Aware Lemmatization**: Uses NLTK's Averaged Perceptron POS Tagger and WordNet Lemmatizer to resolve inflected words back to their dictionary forms (e.g., `"frightened"` -> `"frighten"`, `"thrilled"` -> `"thrill"`).
4. **Context Modifiers**: Evaluates a 2-word sliding window before each lemma to check if it's qualified by `NEGATIONS` or `INTENSIFIERS`.
5. **EmoLex Lookup**: Scores lemmas against the standard 8 basic emotions (*Joy, Sadness, Anger, Fear, Surprise, Disgust, Trust, Anticipation*) and sentiment valences (*Positive, Negative*), weighting them accordingly.


## License

This project is open-source and available under the [MIT License](LICENSE). NRC Emotion Lexicon (EmoLex) remains the intellectual property of the National Research Council Canada (NRC).
