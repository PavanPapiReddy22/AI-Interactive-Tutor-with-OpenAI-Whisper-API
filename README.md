# AI Conversational Tutor

An interactive, AI-powered tutor that quizzes you on any learning material you provide. Paste your text, and the app generates insightful questions, conducts an audio-based quiz, and gives personalized, encouraging feedback—all in your browser.

## Features

- **Custom Material**: Paste any text to generate a quiz tailored to your needs.
- **AI-Generated Questions**: Uses OpenAI GPT-4o to create insightful questions.
- **Conversational Feedback**: Personalized, supportive feedback on your answers.
- **Speech Recognition**: Answer questions by speaking—audio is transcribed using OpenAI Whisper.
- **Text-to-Speech**: Questions and feedback are read aloud using OpenAI TTS.
- **Web Interface**: Built with Streamlit for an easy-to-use, interactive experience.

## Installation

### Prerequisites

- Python >= 3.13
- An OpenAI API key (set as `OPENAI_API_KEY` in a `.env` file)

### Install dependencies

```bash
pip install -r requirements.txt
# or, if using poetry:
# poetry install
```

Or, using the dependencies from `pyproject.toml`:

```bash
pip install openai>=1.101.0 pydub>=0.25.1 python-dotenv>=1.1.1 streamlit>=1.48.1 streamlit-js-eval>=0.1.7 streamlit-webrtc>=0.63.4
```

### Set up environment variables

Create a `.env` file in the project root:

```
OPENAI_API_KEY=your_openai_api_key_here
```

## Usage

Run the Streamlit app:

```bash
streamlit run main.py
```

1. Paste your learning material into the text area.
2. Click "Submit Material" to generate questions.
3. Start the quiz, listen to each question, and answer by speaking.
4. Receive instant, personalized feedback after each answer.

## Project Structure

```
.
├── main.py                # Streamlit app entry point
├── ai_core.py             # Core AI logic (question generation, feedback, audio)
├── pyproject.toml         # Project metadata and dependencies
├── .env                   # Environment variables (not committed)
├── README.md              # This file
└── ...
```

## How it Works

- **main.py**: Handles the web interface, user interaction, and app state.
- **ai_core.py**: Implements all AI features using OpenAI APIs:
  - Generates questions from your material.
  - Evaluates your spoken answers and gives feedback.
  - Transcribes audio and synthesizes speech.

## Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.



---

*Built with [Streamlit](https://streamlit.io/) and [OpenAI](https://openai.com/).*
