# 🎬 AI YouTube Shorts Generator
**The all-in-one automation studio for viral content creation.**

Automate viral growth with this AI Studio! Features: Trend Agent to find hits, Semantic Remixing to rewrite viral clips, professional voiceovers, and HD visuals. It generates SEO metadata and uploads directly to YouTube with one click. Stop editing, start creating with Gemini-powered AI!

## 🚀 Key Features
*   **🔥 Trend Agent (No-Key Scan):** Automatically identifies viral content and high-growth topics by scraping live YouTube data—no API key required.
*   **🧠 Semantic Intelligence:** Uses Gemini 1.5 Flash to *listen* to and understand existing viral videos, creating a unique, improved "remixed" version with a fresh script.
*   **🎙️ AI Voiceovers:** Generates professional narration using Microsoft Edge TTS with multiple regional accents (US/UK) and voices.
*   **🎥 Intelligent Visuals:** Automatically fetches relevant high-definition stock footage from Pexels or remixes source video to match the spoken narrative.
*   **📂 Smart Gallery & Metadata:** Saves every creation with AI-generated titles, tags, and descriptions optimized for the YouTube algorithm.
*   **🚀 Direct-to-Channel Upload:** Integrated YouTube Data API v3 for secure, one-click uploading directly to your channel.
*   **📦 Portable Studio:** Packaged as a single `.exe`, allowing you to run your entire content production pipeline on any Windows machine.

## 🛠️ How to Use
1.  **Launch**: Run `ShortsGenerator.exe` from the `ShortsGenerator_v43` folder.
2.  **Setup Keys**:
    -   Enter your **Gemini API Key** in the sidebar.
    -   (YouTube API Key is now **OPTIONAL** for trends).
3.  **Connect YouTube (Optional)**:
    -   Download your `client_secret.json` from the [Google Cloud Console](https://console.cloud.google.com/).
    -   Place it in the folder next to `ShortsGenerator.exe`.
    -   Click **"Connect Account"** in the sidebar.

## 🛠️ Tech Stack
*   **Frontend:** Streamlit
*   **AI Models:** Google Gemini, OpenAI GPT-4
*   **Engine:** Python, MoviePy, Edge-TTS, Selenium, YT-DLP
*   **API Integration:** YouTube Data API v3, Pexels API

## 🧑‍💻 Developer Setup
If you want to improve this project or run it from source:

1.  **Clone the repo**:
    ```bash
    git clone https://github.com/SirSilth253/youtube-shorts-generator.git
    cd youtube-shorts-generator
    ```
2.  **Create a Virtual Environment**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```
3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Install FFmpeg**:
    This project requires FFmpeg installed on your system path for video rendering.
5.  **Run the App**:
    ```bash
    streamlit run src/app.py
    ```

## 🤝 Contributing
Contributions are welcome! If you have ideas for better editing algorithms, new AI models, or UI improvements:
1. Fork the Project.
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`).
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the Branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

## 📄 License
Distributed under the MIT License. See `LICENSE` for more information.
