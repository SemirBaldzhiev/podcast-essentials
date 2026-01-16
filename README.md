# 🎙️ Podcast Essentials
Homework assigment (mini-pproject) for the Information Retrieval (IR) course during my master program.

A Streamlit-based AI tool that generates concise executive summaries from long-form YouTube podcasts or uploaded transcripts using TextRank and NLP.

## 🚀 Features

* **Dual Input Modes:**
    * **YouTube URL:** Fetches transcripts directly from YouTube videos.
    * **File Upload:** Supports uploading `.txt` transcript files manually (bypasses API bans).
* **Smart Summarization:** Uses `TextRank` (graph-based ranking) to extract key insights.
* **Adaptive Processing:**
    * **Standard Mode:** Fast processing for short clips.
    * **Chunking Strategy:** Automatically splits videos >1 hour into 5-minute segments to prevent freezing and improve quality.
* **Customizable Length:** Choose from "Very Brief" to "Comprehensive" summary levels via a slider.
* **Timestamp Integration:**
    * YouTube summaries include clickable timestamps (e.g., `**10:05**: text...`).
    * File uploads degrade gracefully to clean bullet points.
* **Downloadable Output:** Export the full raw transcript as a `.txt` file.

Video link: https://drive.google.com/file/d/15k_fo_lhom-xPaJtMJdViSf4AxjytQ-o/view?usp=sharing