from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.repository import Repository
from pydantic import BaseModel
from urllib.parse import urlparse
from pathlib import Path
import requests
import tempfile

from app.services.repository_parser import extract_repository_zip

router = APIRouter()

MAX_SIZE = 50 * 1024 * 1024

class GitHubRequest(BaseModel):
    url: str

@router.post("/import-github")
def import_github(data: GitHubRequest, db: Session = Depends(get_db)):

    parsed = urlparse(data.url)

    if parsed.scheme != "https" or parsed.hostname != "github.com":
        raise HTTPException(400, "Only public GitHub URLs are allowed")

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 2:
        raise HTTPException(400, "Use a repository URL: github.com/owner/repo")

    owner, repo = parts

    if not all(
        part and part.replace("-", "").replace("_", "").isalnum()
        for part in (owner, repo)
    ):
        raise HTTPException(400, "Invalid repository URL")

    repo = repo.removesuffix(".git")

    if not repo:
        raise HTTPException(400, "Invalid repository name")

    api_url = f"https://api.github.com/repos/{owner}/{repo}/zipball"

    temp_path = None

    try:
        with requests.get(
            api_url,
            stream=True,
            timeout=30,
            headers={"Accept": "application/vnd.github+json"}
        ) as response:

            if response.status_code != 200:
                raise HTTPException(
                    response.status_code,
                    "Unable to download repository. Check that it is public."
                )

            if not response.url.startswith("https://codeload.github.com/"):
                raise HTTPException(400, "Unexpected download source")

            with tempfile.NamedTemporaryFile(
                suffix=".zip", delete=False
            ) as temp:

                temp_path = Path(temp.name)
                size = 0

                for chunk in response.iter_content(1024 * 1024):
                    if not chunk:
                        continue

                    size += len(chunk)

                    if size > MAX_SIZE:
                        raise HTTPException(413, "Repository exceeds 50 MB")

                    temp.write(chunk)

        result = extract_repository_zip(temp_path)

        db.add(Repository(
            repository_id=result["repository_id"],
            repository_path=result["repository_path"],
            total_files=result["total_files"],
            files=result["files"]
        ))
        db.commit()

        return {
            "message": "GitHub repository imported successfully",
            "source": "github",
            **result
        }

    except HTTPException:
        raise
    except requests.RequestException:
        raise HTTPException(502, "GitHub download failed")
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()