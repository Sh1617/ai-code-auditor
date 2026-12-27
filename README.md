
# AI Code Auditor

An AI-powered code auditing platform that analyzes software repositories to identify security vulnerabilities, potential bugs, code quality issues, and exposed secrets. It combines static analysis, automated scanning, multi-agent workflows using LangGraph, and Google Gemini AI to provide detailed findings, explanations, and suggested fixes.

## Features

- **Repository Upload:** Upload project repositories as ZIP files.
- **GitHub Integration:** Import public GitHub repositories directly using their repository URLs.
- **Security Analysis:** Detect exposed API keys, passwords, tokens, and other sensitive information.
- **Bug Detection:** Identify potential bugs and runtime issues.
- **Code Quality Analysis:** Evaluate code quality, maintainability, and common coding issues.
- **Multi-Agent Architecture:** Uses LangGraph to coordinate specialized security, bug detection, quality, and verification agents.
- **AI-Powered Analysis:** Uses Google Gemini to explain findings, assess their impact, and recommend fixes.
- **Risk Prioritization:** Classifies findings by severity and assigns risk priorities.
- **Scan History:** Store and retrieve previous repository scans.
- **Dashboard:** View repositories, scan results, severity summaries, and scan history.

## Tech Stack

### Frontend
- React 19
- JavaScript
- React Router
- Vite
- CSS

### Backend
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- REST APIs

### AI & Code Analysis
- Google Gemini API
- LangGraph
- Multi-Agent Architecture
- Static Code Analysis
- Secret Detection
- Code Quality Scanning

## Project Structure

```text
AI-Code-Auditor/
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── bug_agent.py
│   │   │   ├── quality_agent.py
│   │   │   ├── security_agent.py
│   │   │   └── verification_agent.py
│   │   │
│   │   ├── database/
│   │   │   └── database.py
│   │   │
│   │   ├── graph/
│   │   │   ├── state.py
│   │   │   └── workflow.py
│   │   │
│   │   ├── models/
│   │   ├── routes/
│   │   ├── scanners/
│   │   └── services/
│   │
│   ├── main.py
│   └── requirements.txt
│
└── frontend/
    ├── public/
    ├── src/
    │   ├── components/
    │   ├── pages/
    │   ├── App.jsx
    │   ├── App.css
    │   └── index.css
    │
    ├── package.json
    └── vite.config.js
```

## Installation & Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd AI-Code-Auditor
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment.

**Windows:**

```powershell
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-dotenv google-genai requests python-multipart
```

### 3. Configure Environment Variables

Create a `.env` file inside the backend directory:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/ai_code_auditor
GEMINI_API_KEY=your_gemini_api_key
```

Configure your PostgreSQL database and add your Google Gemini API key.

**Important:** Never commit your `.env` file or expose API keys publicly.

### 4. Start the Backend Server

From the backend directory, run:

```bash
uvicorn main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Frontend Setup

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome message |
| GET | `/health` | Backend health check |
| POST | `/api/repository/upload-zip` | Upload a repository ZIP |
| POST | `/api/repository/import-github` | Import a public GitHub repository |
| GET | `/api/repository/repositories` | Get all repositories |
| GET | `/api/repository/repository/{repository_id}` | Get repository details |
| GET | `/api/repository/scan-all/{repository_id}` | Run a complete repository scan |
| GET | `/api/repository/scan-secrets/{repository_id}` | Scan for exposed secrets |
| GET | `/api/repository/scan-static/{repository_id}` | Run static analysis |
| GET | `/api/repository/scan-quality/{repository_id}` | Analyze code quality |
| GET | `/api/repository/scan-history/{repository_id}` | Retrieve scan history |
| GET | `/api/repository/scan-details/{scan_id}` | Retrieve previous scan details |

## How It Works

1. **Repository Input:** The user uploads a ZIP file or imports a public GitHub repository.
2. **Repository Extraction:** The backend extracts and processes repository files.
3. **Static Analysis:** Multiple scanners inspect the code for security issues, exposed secrets, and quality problems.
4. **Multi-Agent Analysis:** LangGraph coordinates specialized agents:
   - Security Agent
   - Bug Detection Agent
   - Code Quality Agent
   - Verification Agent
5. **AI Analysis:** Google Gemini analyzes findings and generates explanations, potential impacts, and recommended fixes.
6. **Risk Prioritization:** Findings are organized according to severity and confidence.
7. **Report Generation:** The system generates structured scan results.
8. **Database Storage:** Repository information and scan history are stored in PostgreSQL.
9. **Dashboard Visualization:** Users can review findings, severity summaries, repository details, and previous scans.

## Severity Levels

| Severity | Description |
|---|---|
| CRITICAL | Extremely serious issues requiring urgent attention |
| HIGH | Significant security or code-related risks |
| MEDIUM | Issues that should be addressed |
| LOW | Minor issues and improvements |

## AI Analysis Output

For each analyzed finding, the AI provides:

- Issue identification
- Severity
- Explanation
- Potential impact
- Suggested fix
- Code example
- Confidence level

## Future Improvements

- Real-time code analysis.
- Support for additional programming languages.
- Automated code-fix suggestions.
- GitHub webhook integration.
- CI/CD pipeline integration.
- Advanced vulnerability detection.
- Exportable PDF audit reports.

## License

This project is intended for educational, research, and development purposes.
