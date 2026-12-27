from app.models.scan import Scan
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from app.services.repository_parser import extract_repository_zip
from app.scanners.static_analyzer import scan_static_analysis
from app.scanners.code_quality_scanner import scan_code_quality
from app.scanners.secret_scanner import scan_secrets
from pathlib import Path
from app.scanners.unified_scanner import run_unified_scan

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.repository import Repository

import shutil

import tempfile
import os

router = APIRouter()

MAX_UPLOAD_SIZE = 50 * 1024 * 1024

@router.post("/upload-zip")
async def upload_zip(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(400, "Please upload a ZIP file")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".zip", delete=False
        ) as temp:
            temp_path = Path(temp.name)
            size = 0

            while chunk := await file.read(1024 * 1024):
                size += len(chunk)

                if size > MAX_UPLOAD_SIZE:
                    raise HTTPException(413, "ZIP exceeds 50 MB")

                temp.write(chunk)

        result = extract_repository_zip(temp_path)

        # Save repository metadata in PostgreSQL
        repository = Repository(
            repository_id=result["repository_id"],
            repository_path=result["repository_path"],
            total_files=result["total_files"],
            files=result["files"]
        )

        try:
            db.add(repository)
            db.commit()
            db.refresh(repository)

        except Exception as error:
            db.rollback()

            shutil.rmtree(
                result["repository_path"],
                ignore_errors=True
            )

            raise HTTPException(
                500,
                "Failed to save repository metadata"
            ) from error

        return {
            "message": "Repository uploaded successfully",
            **result
        }

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(400, str(error))
    finally:
        await file.close()
        if temp_path and temp_path.exists():
            temp_path.unlink()



@router.get("/scan-secrets/{repository_id}")
def scan_repository_secrets(repository_id: str):

    import re

    if not re.fullmatch(r"[a-f0-9-]{36}", repository_id):
        raise HTTPException(400, "Invalid repository ID")

    upload_root = Path("uploads").resolve()
    repository_path = (upload_root / repository_id).resolve()

    if not repository_path.is_relative_to(upload_root):
        raise HTTPException(400, "Invalid repository path")

    if not repository_path.is_dir():
        raise HTTPException(404, "Repository not found")

    try:
        result = scan_secrets(str(repository_path))
        return result

    except ValueError as error:
        raise HTTPException(400, str(error))



@router.get("/scan-static/{repository_id}")
def scan_repository_static(repository_id: str):

    import re

    if not re.fullmatch(r"[a-f0-9-]{36}", repository_id):
        raise HTTPException(400, "Invalid repository ID")

    upload_root = Path("uploads").resolve()
    repository_path = (upload_root / repository_id).resolve()

    if not repository_path.is_relative_to(upload_root):
        raise HTTPException(400, "Invalid repository path")

    if not repository_path.is_dir():
        raise HTTPException(404, "Repository not found")

    try:
        return scan_static_analysis(str(repository_path))

    except ValueError as error:
        raise HTTPException(400, str(error))




@router.get("/scan-quality/{repository_id}")
def scan_repository_quality(repository_id: str):

    import re

    if not re.fullmatch(r"[a-f0-9-]{36}", repository_id):
        raise HTTPException(400, "Invalid repository ID")

    upload_root = Path("uploads").resolve()
    repository_path = (upload_root / repository_id).resolve()

    if not repository_path.is_relative_to(upload_root):
        raise HTTPException(400, "Invalid repository path")

    if not repository_path.is_dir():
        raise HTTPException(404, "Repository not found")

    try:
        return scan_code_quality(str(repository_path))

    except ValueError as error:
        raise HTTPException(400, str(error))



@router.get("/scan-all/{repository_id}")
def scan_entire_repository(
    repository_id: str,
    db: Session = Depends(get_db)
):

    import re

    if not re.fullmatch(r"[a-f0-9-]{36}", repository_id):
        raise HTTPException(400, "Invalid repository ID")

    upload_root = Path("uploads").resolve()
    repository_path = (upload_root / repository_id).resolve()

    if not repository_path.is_relative_to(upload_root):
        raise HTTPException(400, "Invalid repository path")

    if not repository_path.is_dir():
        raise HTTPException(404, "Repository not found")

    try:
        # Run the existing unified scanner
        result = run_unified_scan(str(repository_path))

        # Save scan results in PostgreSQL
        scan_record = Scan(
            repository_id=repository_id,
            scan_type="full",
            status="completed",
            total_findings=result.get("total_findings", 0),
            severity_summary=result.get("severity_summary", {}),
            results=result
        )

        try:
            db.add(scan_record)
            db.commit()
            db.refresh(scan_record)

        except Exception as error:
            db.rollback()
            raise HTTPException(
                500,
                "Scan completed but failed to save scan history"
            ) from error

        return {
            **result,
            "scan_id": scan_record.scan_id,
            "scan_saved": True
        }

    except ValueError as error:
        raise HTTPException(400, str(error))

@router.get("/repositories")
def get_repositories(db: Session = Depends(get_db)):

    repositories = (
        db.query(Repository)
        .order_by(Repository.created_at.desc())
        .all()
    )

    return {
        "total_repositories": len(repositories),
        "repositories": [
            {
                "repository_id": repo.repository_id,
                "total_files": repo.total_files,
                "created_at": (
                    repo.created_at.isoformat()
                    if repo.created_at else None
                )
            }
            for repo in repositories
        ]
    }


@router.get("/repository/{repository_id}")
def get_repository_details(
    repository_id: str,
    db: Session = Depends(get_db)
):
    repository = (
        db.query(Repository)
        .filter(Repository.repository_id == repository_id)
        .first()
    )

    if not repository:
        raise HTTPException(
            status_code=404,
            detail="Repository not found"
        )

    return {
        "repository_id": repository.repository_id,
        "repository_path": repository.repository_path,
        "total_files": repository.total_files,
        "files": repository.files,
        "created_at": (
            repository.created_at.isoformat()
            if repository.created_at else None
        )
    }


@router.get("/scan-history/{repository_id}")
def get_scan_history(
    repository_id: str,
    db: Session = Depends(get_db)
):
    import re

    if not re.fullmatch(r"[a-f0-9-]{36}", repository_id):
        raise HTTPException(400, "Invalid repository ID")

    # Check whether the repository exists
    repository = (
        db.query(Repository)
        .filter(Repository.repository_id == repository_id)
        .first()
    )

    if not repository:
        raise HTTPException(404, "Repository not found")

    # Fetch scan history, newest first
    scans = (
        db.query(Scan)
        .filter(Scan.repository_id == repository_id)
        .order_by(Scan.created_at.desc())
        .all()
    )

    return {
        "repository_id": repository_id,
        "total_scans": len(scans),
        "scan_history": [
            {
                "scan_id": scan.scan_id,
                "scan_type": scan.scan_type,
                "status": scan.status,
                "total_findings": scan.total_findings,
                "severity_summary": scan.severity_summary,
                "created_at": (
                    scan.created_at.isoformat()
                    if scan.created_at else None
                )
            }
            for scan in scans
        ]
    }


@router.get("/scan-details/{scan_id}")
def get_scan_details(
    scan_id: str,
    db: Session = Depends(get_db)
):
    import re

    if not re.fullmatch(r"[a-f0-9-]{36}", scan_id):
        raise HTTPException(400, "Invalid scan ID")

    scan = (
        db.query(Scan)
        .filter(Scan.scan_id == scan_id)
        .first()
    )

    if not scan:
        raise HTTPException(404, "Scan not found")

    return {
        "scan_id": scan.scan_id,
        "repository_id": scan.repository_id,
        "scan_type": scan.scan_type,
        "status": scan.status,
        "total_findings": scan.total_findings,
        "severity_summary": scan.severity_summary,
        "results": scan.results,
        "created_at": (
            scan.created_at.isoformat()
            if scan.created_at else None
        )
    }
