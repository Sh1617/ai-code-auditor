
# AI Code Auditor – System Architecture

## 1. Overview

AI Code Auditor is an AI-powered repository auditing system designed to identify security vulnerabilities, potential bugs, exposed secrets, and code quality issues in software repositories.

The application follows a modular architecture consisting of:

- React frontend for user interaction.
- FastAPI backend for API handling and business logic.
- Static analysis scanners for code inspection.
- LangGraph for multi-agent orchestration.
- Google Gemini for AI-powered finding analysis.
- PostgreSQL for repository metadata and scan history.

The system supports repository uploads through ZIP files and imports from public GitHub repositories.

---

## 2. High-Level Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]

    B --> C[FastAPI Backend]

    C --> D[Repository Upload]
    C --> E[GitHub Import]

    D --> F[Repository Parser]
    E --> F

    F --> G[Repository Storage]

    G --> H[Unified Scanner]

    H --> I[Secret Scanner]
    H --> J[Static Analyzer]
    H --> K[Code Quality Scanner]

    I --> L[Combined Findings]
    J --> L
    K --> L

    L --> M[AI Sanitizer]
    M --> N[Google Gemini AI]

    N --> O[LangGraph Workflow]

    O --> P[Security Agent]
    P --> Q[Bug Agent]
    Q --> R[Quality Agent]
    R --> S[Verification Agent]

    S --> T[Final Audit Results]

    T --> U[PostgreSQL Database]
    T --> B
```

---

## 3. Architecture Components

### 3.1 Frontend Layer

**Technology:** React 19, JavaScript, React Router, Vite.

Responsibilities:

- Provide the user interface.
- Allow users to upload repository ZIP files.
- Support GitHub repository imports.
- Communicate with backend REST APIs.
- Display repository information.
- Present security, bug, and quality findings.
- Display scan results and severity information.

The frontend communicates with the FastAPI backend using HTTP requests.

### 3.2 API Layer

**Technology:** FastAPI.

Main entry point:

`backend/main.py`

Responsibilities:

- Initialize the FastAPI application.
- Configure CORS.
- Register repository upload and GitHub import routes.
- Handle incoming API requests.
- Validate requests and return JSON responses.
- Connect frontend operations with backend services.

Main route modules:

- `upload.py`
- `github.py`

### 3.3 Repository Processing Layer

**File:** `repository_parser.py`

Responsibilities:

1. Receive an uploaded ZIP archive or downloaded GitHub repository.
2. Validate repository archive structure.
3. Extract supported source-code files.
4. Reject unsafe file paths and symbolic links.
5. Ignore unsupported file extensions.
6. Store extracted repository files.
7. Generate a unique repository ID.
8. Return repository metadata.

Supported file extensions include:

- Python
- JavaScript
- TypeScript
- Java
- C and C++
- Go
- Rust
- PHP
- Ruby
- SQL
- HTML and CSS
- JSON and YAML

### 3.4 Scanning Layer

The scanning layer performs automated code inspection.

**Secret Scanner**

File: `secret_scanner.py`

Identifies potentially exposed sensitive information, including:

- API keys
- Passwords
- Authentication tokens
- Private keys
- Other credential patterns

**Static Analyzer**

File: `static_analyzer.py`

Performs static code analysis to identify potential security vulnerabilities and code issues.

**Code Quality Scanner**

File: `code_quality_scanner.py`

Uses Ruff to identify Python code quality issues, linting violations, and maintainability problems.

**Unified Scanner**

File: `unified_scanner.py`

Coordinates the scanning process.

Responsibilities:

- Execute individual scanners.
- Collect scanner outputs.
- Combine findings.
- Prepare findings for AI analysis.
- Invoke the LangGraph workflow.
- Generate consolidated audit results.

---

## 4. Multi-Agent Architecture

The system uses LangGraph to coordinate specialized agents.

Each agent receives shared workflow state and processes relevant findings.

### 4.1 Shared State

File: `graph/state.py`

The `CodeAuditState` maintains information throughout the workflow.

Important state fields:

| Field | Purpose |
|---|---|
| repository_path | Repository location |
| scanner_results | Individual scanner outputs |
| findings | Combined scanner findings |
| security_analysis | Security-related findings |
| bug_analysis | Bug-related findings |
| quality_analysis | Code quality findings |
| verification_results | Final verified findings |
| errors | Workflow errors |

### 4.2 Security Agent

File: `agents/security_agent.py`

Responsibilities:

- Identify security-related findings.
- Extract Bandit and Semgrep findings.
- Identify sensitive information findings.
- Return security analysis results.

### 4.3 Bug Detection Agent

File: `agents/bug_agent.py`

Responsibilities:

- Identify bug-related findings.
- Filter runtime-related issues.
- Extract potential runtime errors.
- Return bug analysis results.

### 4.4 Code Quality Agent

File: `agents/quality_agent.py`

Responsibilities:

- Extract Ruff scanner findings.
- Identify code quality issues.
- Return quality analysis results.

### 4.5 Verification Agent

File: `agents/verification_agent.py`

Responsibilities:

- Combine outputs from specialized agents.
- Identify duplicate findings.
- Remove duplicate records.
- Produce the final verified findings list.

### 4.6 LangGraph Workflow

File: `graph/workflow.py`

The workflow defines the execution sequence:

```mermaid
flowchart TD
    A([START]) --> B[Security Agent]
    B --> C[Bug Agent]
    C --> D[Quality Agent]
    D --> E[Verification Agent]
    E --> F([END])
```

The agents execute sequentially using a shared state object.

The verification agent combines the results and removes duplicates before returning the final workflow output.

---

## 5. AI Analysis Layer

**Technology:** Google Gemini API.

Main files:

- `services/gemini_service.py`
- `services/ai_analyzer.py`
- `services/ai_sanitizer.py`

### AI Analysis Process

1. Receive findings from the scanning layer.
2. Remove sensitive information from the input.
3. Prepare a structured prompt.
4. Send findings to Google Gemini.
5. Generate explanations and suggested fixes.
6. Parse the AI response as JSON.
7. Validate the response structure.
8. Retry failed or invalid responses up to three attempts.
9. Sanitize the generated response.
10. Return structured analysis.

### AI Output Structure

Each analyzed finding contains:

| Field | Description |
|---|---|
| issue | Identified issue |
| severity | Issue severity |
| explanation | Explanation of the problem |
| impact | Potential impact |
| suggested_fix | Recommended solution |
| code_example | Example of a possible fix |
| confidence | Analysis confidence |

The analyzer processes a maximum of 20 findings per Gemini request.

### Security and Sanitization

The AI sanitizer helps protect sensitive information before external AI processing.

It supports redaction of:

- AWS access keys
- GitHub tokens
- Private key headers
- Password and API-key assignments
- Bearer tokens

It also sanitizes AI-generated text before returning it.

---

## 6. Database Architecture

**Technology:** PostgreSQL and SQLAlchemy.

Main directory:

`backend/app/database/`

### Repository Model

File: `models/repository.py`

Stores repository information.

Important fields:

- `repository_id`
- `repository_path`
- `total_files`
- `files`
- `created_at`

### Scan Model

File: `models/scan.py`

Stores audit scan information.

Important fields:

- `scan_id`
- `repository_id`
- `scan_type`
- `status`
- `total_findings`
- `severity_summary`
- `results`
- `created_at`

### Database Relationship

```mermaid
erDiagram
    REPOSITORIES ||--o{ SCANS : contains

    REPOSITORIES {
        string repository_id PK
        string repository_path
        integer total_files
        json files
        datetime created_at
    }

    SCANS {
        string scan_id PK
        string repository_id FK
        string scan_type
        string status
        integer total_findings
        json severity_summary
        json results
        datetime created_at
    }
```

One repository can have multiple scan records.

The database stores repository metadata and scan history, while extracted source files are stored in the backend uploads directory.

---

## 7. End-to-End Data Flow

The complete auditing process follows these steps:

**Step 1 – Repository Input**

The user uploads a ZIP file or provides a public GitHub repository URL.

**Step 2 – Repository Extraction**

The backend downloads or receives the archive and extracts supported source-code files.

**Step 3 – Repository Registration**

A unique repository ID is generated, and repository metadata is saved in PostgreSQL.

**Step 4 – Automated Scanning**

The unified scanner executes:

- Secret scanning
- Static code analysis
- Code quality analysis

**Step 5 – Finding Collection**

The scanner outputs are combined into a structured findings list.

**Step 6 – AI Processing**

Sensitive information is sanitized before findings are submitted to Google Gemini for explanation and remediation suggestions.

**Step 7 – Multi-Agent Processing**

LangGraph coordinates the security, bug, quality, and verification agents.

**Step 8 – Verification**

The verification agent combines relevant findings and removes duplicates.

**Step 9 – Result Storage**

The consolidated scan results are saved in PostgreSQL.

**Step 10 – Result Presentation**

The backend returns structured JSON results for the frontend to display.

---

## 8. Backend API Communication

The frontend communicates with the backend through REST APIs.

| Method | Endpoint | Responsibility |
|---|---|---|
| GET | `/` | Backend status |
| GET | `/health` | Health check |
| POST | `/api/repository/upload-zip` | Upload repository |
| POST | `/api/repository/import-github` | Import GitHub repository |
| GET | `/api/repository/repositories` | List repositories |
| GET | `/api/repository/repository/{repository_id}` | Repository details |
| GET | `/api/repository/scan-all/{repository_id}` | Complete repository scan |
| GET | `/api/repository/scan-secrets/{repository_id}` | Secret scanning |
| GET | `/api/repository/scan-static/{repository_id}` | Static analysis |
| GET | `/api/repository/scan-quality/{repository_id}` | Code quality analysis |
| GET | `/api/repository/scan-history/{repository_id}` | Scan history |
| GET | `/api/repository/scan-details/{scan_id}` | Individual scan details |

---

## 9. Error Handling and Reliability

The architecture includes several error-handling mechanisms:

- ZIP file size validation.
- Repository extraction validation.
- Unsafe path and symbolic-link rejection.
- Repository ID validation.
- Database transaction rollback.
- Scanner timeout handling.
- Scanner availability checks.
- Gemini API retry handling.
- AI response JSON validation.
- Sensitive information sanitization.

These mechanisms help improve reliability and reduce the risk of unsafe repository processing.

---

## 10. Technology Stack Summary

| Layer | Technology |
|---|---|
| Frontend | React 19 |
| Frontend Build Tool | Vite |
| Routing | React Router |
| Backend | Python, FastAPI |
| API Architecture | REST |
| AI Model | Google Gemini |
| Agent Orchestration | LangGraph |
| Static Analysis | Bandit, Semgrep |
| Code Quality | Ruff |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| Version Control | Git, GitHub |

---

## 11. Design Principles

The project follows these architectural principles:

- **Modularity:** Separate scanners, agents, services, routes, and database models.
- **Separation of Concerns:** Each component has a specific responsibility.
- **Scalability:** Individual scanning and agent components can be extended independently.
- **Security:** Validate uploaded repositories and sanitize sensitive information before AI processing.
- **Maintainability:** Use reusable services and structured workflow state.
- **Reliability:** Validate AI responses and implement retry mechanisms.

---

## 12. Future Architecture Improvements

Potential improvements include:

- Parallel execution of independent scanning agents.
- Background scan processing using Celery or task queues.
- Streaming scan progress to the frontend.
- Additional programming language support.
- Automated code remediation.
- GitHub pull request integration.
- CI/CD pipeline integration.
- Advanced authentication and role-based access control.
- Distributed scanning for large repositories.
- Improved observability and monitoring.

---

## Conclusion

AI Code Auditor combines automated static analysis, secret detection, code quality scanning, multi-agent orchestration, and LLM-powered explanations into a unified repository auditing workflow.

FastAPI manages API communication, LangGraph coordinates specialized agents, Google Gemini provides contextual explanations and suggested fixes, and PostgreSQL maintains repository metadata and scan history.
