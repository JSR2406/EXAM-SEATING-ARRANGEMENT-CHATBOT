# Conversational UI Prototype · Exam Seating Repository

This repository's existing code is a generic chatbot UI/backend wrapper, substantially overlapping the general chatbot project. Before the separate provisional seating draft, it did not contain a seating allocation algorithm, room/student data model, exam scheduling or conflict validation. The new reviewer-only vertical slice implements deterministic synthetic room capacity and optional same-group-per-room limits; it is not a verified exam system. The current hardening draft intentionally serves a stateless, deterministic text-only UI demo; no model inference, RAG, voice, database retention, upload or seating functionality is claimed.

**Prior deployment link is historical and not verified to serve this draft.** This draft has not been merged or deployed. Never submit real student records or private documents.

## 🛠️ Historical Technology Stack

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
   pip install -r requirements-demo.txt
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

The original files primarily implement a general-purpose chatbot. The separate provisional seating reviewer API is a bounded deterministic synthetic allocation, not a working exam administration product. This demo exposes process health and a bounded fixed capability message only. Legacy chatbot/RAG/voice/session code is retained but not mounted; it requires a separate authorized identity, cost and data isolation review. See [demo boundary](docs/DEMO_BOUNDARY.md) and [seating review boundary](docs/SEATING_PREVIEW.md).

For code review, open a scoped [issue](https://github.com/JSR2406/EXAM-SEATING-ARRANGEMENT-CHATBOT/issues) or [pull request](https://github.com/JSR2406/EXAM-SEATING-ARRANGEMENT-CHATBOT/pulls) with a reproducible case and the relevant verification result.
