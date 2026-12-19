# Conversational AI Prototype · Exam Seating Repository

[![Vercel Deployment](https://img.shields.io/badge/Vercel-Deployed-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://mini-project-ai-backend.vercel.app)
[![Tech Stack](https://img.shields.io/badge/Tech%20Stack-React%20%2B%20FastAPI-blue?style=for-the-badge)](https://mini-project-ai-backend.vercel.app)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

An intelligent, full-stack AI chatbot platform featuring Retrieval-Augmented Generation (RAG), voice interaction, and real-time sentiment analysis. Designed for a premium user experience with a sleek, responsive interface.

---

## 🚀 Live Demo
Experience the platform here: **[https://exam-seating-chatbot.vercel.app/](https://exam-seating-chatbot.vercel.app/)**

---

## ✨ Key Features

- **🧠 Advanced RAG Engine**: Upload documents (PDF, Docx, Text) and chat with your data using context-aware responses.
- **🎙️ Voice Interaction**: Full support for Speech-to-Text (STT) and Text-to-Speech (TTS) for hands-free engagement.
- **🎭 Sentiment Analysis**: Real-time detection of user sentiment to tailor AI responses and provide emotional insights.
- **📊 Analytics Dashboard**: Gain deep insights into conversation metrics, user engagement, and platform performance.
- **🎨 Premium UI/UX**: Built with React, Tailwind CSS, and Framer Motion for smooth animations and a modern aesthetic.
- **🛡️ Secure & Scalable**: Robust FastAPI backend with PostgreSQL/SQLAlchemy and ChromaDB for vector storage.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React, Vite, TypeScript, Tailwind CSS, Framer Motion, Lucide Icons |
| **Backend** | FastAPI, Python, LangChain, OpenAI API |
| **Database** | PostgreSQL, ChromaDB (Vector Store), SQLAlchemy |
| **Deployment** | Vercel (Frontend & Serverless Functions) |
| **Utilities** | TextBlob (Sentiment), SoundFile (Audio), Axios |

---

## 🏗️ Project Structure

```bash
├── backend/            # FastAPI Application
│   ├── app/            # Core logic, API routes, and models
│   ├── alembic/        # Database migrations
│   └── requirements.txt # Python dependencies
├── frontend/           # React + Vite Application
│   ├── src/            # Components, pages, and hooks
│   └── package.json    # Frontend dependencies
├── api/                # Vercel serverless entry point
└── vercel.json         # Deployment configuration
```

---

## 💻 Local Setup

### Backend
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables in `.env`.
5. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

---

## 📈 Roadmap & Future Enhancements
- [ ] Multi-lingual Voice Support
- [ ] Integration with more LLM providers (Gemini, Anthropic)
- [ ] Real-time Collaboration in Chat
- [ ] Advanced PDF OCR processing

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

Built with ❤️ by [Janmejay Singh](https://github.com/JSR2406)

## Engineering review

| Implementation area | Code or documentation |
| --- | --- |
| Existing FastAPI conversational service | [`backend`](backend) |
| React interface | [`frontend`](frontend) |
| General chatbot tests | [`test_capabilities.py`](test_capabilities.py) |
| Basic test script | [`test_simple.py`](test_simple.py) |

The current files primarily implement a general-purpose chatbot. An exam-specific seating allocation algorithm is not established by the current implementation guide.

For code review, open a scoped [issue](https://github.com/JSR2406/EXAM-SEATING-ARRANGEMENT-CHATBOT/issues) or [pull request](https://github.com/JSR2406/EXAM-SEATING-ARRANGEMENT-CHATBOT/pulls) with a reproducible case and the relevant verification result.
