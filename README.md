\# AI Meeting Assistant



An AI-powered meeting assistant that converts audio recordings into text, generates structured meeting summaries, and allows users to ask questions about meeting discussions.



Built using Python, Streamlit, Faster-Whisper, and Ollama.



\## Features



\- \*\*Audio Transcription:\*\* Convert MP3, WAV, and M4A recordings into text using Faster-Whisper.

\- \*\*AI Meeting Summary:\*\* Generate meeting summaries using the local Qwen3 4B model.

\- \*\*Key Insights:\*\* Extract important discussion points, decisions, and action items.

\- \*\*Chat with Meeting:\*\* Ask questions about the meeting transcript.

\- \*\*PDF Report:\*\* Generate downloadable meeting reports.

\- \*\*Transcript Export:\*\* Download meeting transcripts as TXT files.

\- \*\*Meeting History:\*\* Save and revisit previous meetings.

\- \*\*Dashboard:\*\* View meeting statistics and recent activity.



\## Tech Stack



| Technology | Purpose |

|---|---|

| Python | Core programming |

| Streamlit | User interface |

| Faster-Whisper | Audio transcription |

| Ollama | Local AI inference |

| Qwen3 4B | Meeting summarization and Q\&A |

| ReportLab | PDF generation |

| JSON | Meeting history storage |



\## Architecture



```mermaid

flowchart TD

&#x20;   A\[Upload Meeting Audio] --> B\[Faster-Whisper]

&#x20;   B --> C\[Meeting Transcript]

&#x20;   C --> D\[Ollama - Qwen3 4B]

&#x20;   D --> E\[AI Summary and Insights]

&#x20;   C --> F\[Chat with Meeting]

&#x20;   E --> G\[PDF Report]

&#x20;   C --> H\[TXT Export]

&#x20;   E --> I\[Meeting History]

```



\## Project Structure



```text

AI-Meeting-Assistant/

│

├── src/

│   ├── transcriber.py

│   ├── ai\_summary.py

│   ├── pdf\_generator.py

│   └── history\_manager.py

│

├── app.py

├── requirements.txt

├── .gitignore

└── README.md

```



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone https://github.com/Pushpak138/AI-Meeting-Assistant.git

cd AI-Meeting-Assistant

```



\### 2. Create a virtual environment



```bash

python -m venv venv

```



\### 3. Activate the environment



Windows PowerShell:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



\### 4. Install dependencies



```bash

pip install -r requirements.txt

```



\### 5. Install and start Ollama



Install Ollama from https://ollama.com/



Download the required model:



```bash

ollama pull qwen3:4b

```



Make sure Ollama is running before using AI summarization and meeting chat.



\### 6. Run the application



```bash

streamlit run app.py

```



The application will open in your browser.



\## Current Scope



\- Designed as a local AI meeting assistant.

\- Uses local Ollama inference for AI-generated summaries and answers.

\- Transcription quality depends on audio clarity and language.

\- Speaker diarization is not currently implemented.

\- Ollama must be running for AI features.



\## Future Improvements



\- Speaker identification and diarization.

\- More export formats.

\- Improved transcript editing and search.

\- Automated testing and deployment.

\- Additional meeting analytics.



\## Author



\*\*Pushpak Gangad\*\*



AI \& ML Graduate | Aspiring AI Developer



GitHub: https://github.com/Pushpak138



\---



If you find this project useful, consider giving the repository a star!

