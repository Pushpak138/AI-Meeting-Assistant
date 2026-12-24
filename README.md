# AI Meeting Assistant

An AI-powered meeting assistant that converts audio recordings into text, generates structured meeting summaries, extracts key discussion points and action items, and allows users to ask questions about meeting discussions.

Built using **Python, Streamlit, Faster-Whisper, and Ollama** with locally running AI models.

## Features

- **Audio Transcription:** Convert MP3, WAV, and M4A meeting recordings into text using Faster-Whisper.
- **AI Meeting Summary:** Generate structured meeting summaries using Qwen3 4B.
- **Key Discussion Points:** Extract important topics and decisions from meetings.
- **Action Items & Tasks:** Identify tasks and follow-up actions.
- **Chat with Meeting:** Ask questions about meeting discussions using AI.
- **PDF Report:** Generate downloadable meeting summary reports.
- **Transcript Export:** Download meeting transcripts as TXT files.
- **Meeting History:** Save and access previous meeting records.
- **Dashboard:** View meeting statistics and recent activity.

## Application Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### New Meeting – Audio Upload
![New Meeting](screenshots/new-meeting.png)

### AI Meeting Summary
![AI Meeting Summary](screenshots/ai-summary.png)

### Action Items & Tasks
![Action Items](screenshots/action-items.png)

### Chat with Meeting
![Chat with Meeting](screenshots/meeting-chat.png)

### Meeting History
![Meeting History](screenshots/meeting-history.png)

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Faster-Whisper | Audio transcription |
| Ollama | Local AI model execution |
| Qwen3 4B | Meeting summarization and Q&A |
| ReportLab | PDF report generation |
| JSON | Meeting history storage |

## System Architecture

```mermaid
flowchart TD
    A[Upload Meeting Audio] --> B[Faster-Whisper]
    B --> C[Meeting Transcript]
    C --> D[Ollama - Qwen3 4B]
    D --> E[AI Summary and Insights]
    C --> F[Chat with Meeting]
    E --> G[PDF Report]
    C --> H[TXT Export]
    E --> I[Meeting History]
```

## Project Structure

```text
AI-Meeting-Assistant/
│
├── screenshots/
│   ├── dashboard.png
│   ├── new-meeting.png
│   ├── ai-summary.png
│   ├── action-items.png
│   ├── meeting-chat.png
│   └── meeting-history.png
│
├── src/
│   ├── transcriber.py
│   ├── ai_summary.py
│   ├── pdf_generator.py
│   └── history_manager.py
│
├── uploads/
├── outputs/
├── app.py
├── requirements.txt
├── .gitignore
├── meeting_history.json
└── README.md
```

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Pushpak138/AI-Meeting-Assistant.git
cd AI-Meeting-Assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Install Ollama

Download and install Ollama:

https://ollama.com/

Pull the Qwen3 4B model:

```bash
ollama pull qwen3:4b
```

Make sure Ollama is running before using AI summarization and chat features.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## Current Scope & Limitations

- Designed as a locally running AI meeting assistant.
- Uses Faster-Whisper for speech-to-text transcription.
- Uses Ollama and Qwen3 4B for local AI inference.
- Transcription quality depends on audio clarity and language.
- AI summarization and chat require Ollama and the downloaded model.
- Automatic speaker diarization is not currently implemented.

## Future Improvements

- Speaker diarization and speaker identification.
- Additional export formats.
- Transcript editing and search.
- Automated testing and deployment.
- Advanced meeting analytics.

## Author

**Pushpak Gangad**

B.E. Artificial Intelligence & Machine Learning Graduate | Aspiring AI Developer

GitHub: https://github.com/Pushpak138

---

If you find this project useful, consider giving it a ⭐ on GitHub!