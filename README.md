# Resume Evaluator

> AI-powered resume analysis for comparing PDF or DOCX resumes with job descriptions.

![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-black?logo=flask)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?logo=google&logoColor=white)
![License](https://img.shields.io/badge/license-TBD-lightgrey)

Resume Evaluator uploads a resume, extracts its text, compares it with a job description using Google Gemini, and presents structured fit information in a browser interface.

---

## Preview

> Add real screenshots to `docs/screenshots/` to replace these placeholders.

| Application | Results |
|---|---|
| ![Application placeholder](https://placehold.co/900x520/111827/ffffff?text=Add+upload+screen+here) | ![Results placeholder](https://placehold.co/900x520/111827/ffffff?text=Add+evaluation+results+here) |

Recommended screenshots:

- `docs/screenshots/home.png` — upload form and job-description field
- `docs/screenshots/results.png` — structured Gemini evaluation
- `docs/screenshots/error.png` — validation/provider error handling

## Features

- Upload PDF or DOCX resumes
- Paste or enter a target job description
- Extract resume text locally
- Evaluate candidate/job fit with Google Gemini
- Display:
  - Role fit
  - Match percentage
  - Required and preferred skills
  - Minimum experience comparison
  - Educational qualification
  - Responsibilities
  - Positive and negative points
- Friendly browser-side error and loading states

## How it works

```mermaid
flowchart LR
    U[User] --> F[Flask web interface]
    F --> V[Upload validation]
    V -->|PDF| P[pypdf text extraction]
    V -->|DOCX| D[python-docx text extraction]
    P --> G[Gemini evaluation]
    D --> G
    J[Job description] --> G
    G --> R[Structured JSON response]
    R --> F
```

## Project structure

```text
Week1/day5/
├── app.py              # Flask application and upload route
├── API_GEMINI.py       # Gemini client and PDF/DOCX evaluation
├── upload_N_validate.py
├── templates/
│   └── index.html      # Browser interface
├── pyproject.toml      # Project dependencies
├── uv.lock             # Locked dependencies
└── README.md
```

## Requirements

- Python 3.14 (the version currently declared in `.python-version` and `pyproject.toml`)
- [uv](https://docs.astral.sh/uv/) recommended
- A Google Gemini API key
- Git

> Azure App Service may not offer every newly released Python version. Before Azure deployment, confirm supported runtimes and consider changing the project to a supported 3.x version such as 3.11 or 3.12.

## Setup after cloning

### 1. Clone the repository

If this project is in the course monorepo:

```bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_REPOSITORY_DIRECTORY>/Week1/day5
```

If you copied `day5` into its own repository:

```bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_REPOSITORY_DIRECTORY>
```

To update an existing clone:

```bash
git pull origin master
cd Week1/day5
```

Use `main` instead of `master` if that is your repository's default branch.

### 2. Create the environment

Using `uv`:

```bash
uv sync
```

Using standard Python:

```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows PowerShell
python -m pip install --upgrade pip
python -m pip install flask google-genai pydantic pypdf python-docx python-dotenv
```

### 3. Configure Gemini

Set the API key in your terminal:

macOS/Linux:

```bash
export GEMINI_API_KEY="your-api-key"
```

Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="your-api-key"
```

Alternatively, an `.env` file may be used. The current `API_GEMINI.py` resolves a repository-relative `.env` path and calls `load_dotenv`; verify that path matches your checkout. A shell environment variable is the simplest local option.

```dotenv
GEMINI_API_KEY=your-api-key
```

Never commit `.env`, API keys, publish profiles, or Azure credentials.

### 4. Run locally

Using `uv`:

```bash
uv run python app.py
```

Or, in an activated virtual environment:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

The current application uses Flask's development server and `debug=True`. Use it only for local development.

## Local verification

1. Open `/`.
2. Choose a PDF or DOCX resume.
3. Paste a job description.
4. Select **Evaluate resume**.
5. Confirm the structured result or error appears.

## Configuration

| Setting | Purpose |
|---|---|
| `GEMINI_API_KEY` | Authenticates requests to Google Gemini |
| `MODEL_NAME` | Gemini model identifier in `API_GEMINI.py` |
| `MAX_CONTENT_LENGTH` | Flask upload limit (currently 10 MB) |

Confirm that `MODEL_NAME` in `API_GEMINI.py` is a model supported by the installed Google GenAI SDK and your account.

## Azure App Service setup

This project is suitable for Azure App Service learning/deployment, but the repository should first be prepared for production.

### Required Azure preparation

- Choose a Python runtime supported by Azure.
- Add Gunicorn.
- Remove or guard `debug=True`.
- Add a health route such as `/health`.
- Add `GEMINI_API_KEY` to Azure App Service **Environment variables/Application settings**.
- Configure a startup command, for example:

  ```bash
  gunicorn --bind=0.0.0.0 --timeout 600 app:app
  ```

- Keep secrets out of GitHub and application source.
- Use the project folder as the deployment package when deploying the monorepo.

### High-level Azure steps

1. Create a Linux Azure App Service and Free F1 plan.
2. Select an Azure-supported Python runtime.
3. Add `GEMINI_API_KEY` in App Service configuration.
4. Set the startup command.
5. Deploy through GitHub Actions or manually.
6. Open `https://<app-name>.azurewebsites.net`.
7. Review deployment and application logs.

Azure plans, Python runtimes, and features change over time. Verify the current Azure portal options before deployment.

### GitHub Actions learning flow

1. Create the Azure App Service.
2. Add the publish profile to GitHub Actions secrets, or configure OIDC/federated credentials.
3. Add a workflow under `.github/workflows/`.
4. Set up Python.
5. Install dependencies.
6. Run syntax/tests.
7. Deploy to App Service.
8. Add a deployment status or environment badge.

OIDC/federated credentials are preferable to publish profiles for an ongoing setup, but publish profiles are easier for initial learning.

## Git and generated files

The repository should not include:

- `.venv/`
- `.env`
- `__pycache__/`
- `*.pyc`
- Upload/storage folders containing resumes
- Azure publish profiles

The project should add or confirm entries such as:

```gitignore
.venv/
.env
__pycache__/
*.py[cod]
*.publishsettings
```

## Known deployment caveats

- Python 3.14 may not be available on Azure App Service.
- Flask's built-in server is for development, not production.
- Gunicorn and Azure startup configuration are not currently evident in the project setup.
- Gemini calls are synchronous and can consume a worker for the provider request duration.
- Azure Free tier limits, cold starts, CPU, memory, and request behavior may affect document evaluation.
- Gemini usage/API billing is separate from Azure hosting.

## Troubleshooting

### `GEMINI_API_KEY environment variable is not set`

- Export the variable in the shell used to run the app.
- Confirm Azure App Settings contains `GEMINI_API_KEY`.
- Check `load_dotenv`/relative `.env` path resolution.

### Azure cannot find `app.py`

Deploy `Week1/day5` as the application root, or set Azure's deployment/startup working directory appropriately.

### Dependency installation fails

- Confirm Azure supports the selected Python version.
- Check `pyproject.toml`/`uv.lock`.
- Prefer a single, clear requirements/dependency mechanism for the first deployment.

### DOCX/PDF upload fails

- Confirm supported MIME/extension handling.
- Check the 10 MB limit.
- Test with a non-password-protected, non-malformed document.

### Gemini model error

- Verify `MODEL_NAME`.
- Confirm model availability for the configured account/API.
- Check SDK and Google API error logs.

## Privacy and responsible use

Resume data can contain sensitive personal information. This application should:

- Avoid persistent resume storage unless explicitly required.
- Avoid logging document contents.
- Explain third-party processing by Gemini.
- Apply rate limits and upload limits.
- Provide a privacy notice before collecting real resumes.
- Use evaluation output as decision support, not an automated hiring decision.

## Contributing

1. Create a feature branch.
2. Make focused changes.
3. Test PDF, DOCX, validation, and Gemini error paths.
4. Open a pull request.

## License

Add a license file and update the badge once the project license is chosen.