# YT Thesis Agent

A REST API service built with **FastAPI**, **LangChain**, and **Groq** for extracting YouTube video subtitles and generating structured summaries.

---

## Features

* Extract and clean YouTube video subtitles by URL and language code.
* Analyze transcripts via Groq LLM with structured output validation.
* Generate a concise summary and a list of key takeaways in the requested response language.
* Dedicated error handling for invalid URLs, unavailable subtitles, LLM output parsing failures, and upstream provider errors.
* Interactive Swagger UI documentation (`/docs`)

---

## Tech Stack

* **Python 3.13+**
* **FastAPI** + **Uvicorn**
* **LangChain** (`langchain-core`, `langchain-groq`, `langchain-classic`)
* **Pydantic / pydantic-settings**
* **youtube-transcript-api**

---

## Project Structure

```text
yt-thesis-agent/
├── app/
│   ├── api/
│   │   └── routes.py          # HTTP routes and domain-to-HTTP exception mapping
│   ├── services/
│   │   ├── youtube.py         # YouTube subtitle fetching and text cleanup
│   │   └── analyzer.py        # LLM transcript analysis service (Groq)
│   ├── config_reader.py       # Environment variables and secrets loader
│   ├── schemas.py             # Pydantic request/response models
│   └── main.py                # FastAPI application entry point
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup & Installation
1. Clone the repository and create a virtual environment
```bash
git clone https://github.com/YeCodeAI/yt-theses-agent
cd yt-thesis-agent
```

2. Install dependencies
```bash
uv sync
```

3. Configure environment variables
Create a .env file in the root directory and specify your Groq API key and model name:
```
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

4. Run the server
```bash
uvicorn app.main:app --reload
```

Once running, the API is available at http://127.0.0.1:8000 and Swagger UI docs can be accessed at http://127.0.0.1:8000/docs

## API Endpoints
**GET /health**:
```json
{
  "code": 200,
  "status": "OK"
}
```

**GET /v1/get_subtitles**:
Fetches and returns cleaned subtitle text for a given YouTube video.

| Parametr | Type | Required | Description |
| --- | --- | --- | --- |
| url | string | yes | YouTube video URL |
| lang_subtitles | string | yes | Subtitle language code |

**GET /v1/analyz**:
Extracts video subtitles and generates a structured summary with key takeaways.
| Parametr | Type | Required | Description |
| --- | --- | --- | --- |
| url | string | yes | YouTube video URL |
| lang_subtitles | string | yes | Subtitle language code |
| lang_response | string | yes | Target language for the generated response |

Example reponse:
```json
{
  "video_id": "3hSe71VTBoY",
  "summary": "A concise overview of the video...",
  "key_points": [
    "First key takeaway from the video.",
    "Second key takeaway from the video."
  ]
}
```
