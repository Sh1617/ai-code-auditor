
import zipfile
import uuid
import shutil
from pathlib import Path, PurePosixPath

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".java", ".cpp", ".c", ".h", ".go",
    ".rs", ".php", ".rb", ".sql",
    ".html", ".css", ".json", ".yaml", ".yml"
}


def extract_repository_zip(zip_path: Path):

    repo_id = str(uuid.uuid4())
    destination = (UPLOAD_DIR / repo_id).resolve()
    destination.mkdir(parents=True)

    extracted_files = []

    try:
        with zipfile.ZipFile(zip_path, "r") as archive:

            entries = archive.infolist()

            # Limit total number of files
            if len(entries) > 5000:
                raise ValueError("Repository contains too many files")

            # Limit total uncompressed size
            total_size = sum(item.file_size for item in entries)

            if total_size > 100 * 1024 * 1024:
                raise ValueError(
                    "Uncompressed repository exceeds 100 MB"
                )

            for item in entries:

                if item.is_dir():
                    continue

                # Reject Windows-style path traversal
                if "\\" in item.filename:
                    raise ValueError("Unsafe file path detected")

                relative_path = PurePosixPath(item.filename)

                # Reject absolute paths and parent traversal
                if (
                    relative_path.is_absolute()
                    or ".." in relative_path.parts
                ):
                    raise ValueError("Unsafe file path detected")

                # Reject symbolic links
                file_mode = item.external_attr >> 16

                if (file_mode & 0o170000) == 0o120000:
                    raise ValueError("Symbolic links are not allowed")

                target = (
                    destination / Path(*relative_path.parts)
                ).resolve()

                # Ensure file stays inside repository directory
                if not target.is_relative_to(destination):
                    raise ValueError("Invalid extraction path")

                # Skip files larger than 10 MB
                if item.file_size > 10 * 1024 * 1024:
                    continue

                # Process only supported programming files
                if target.suffix.lower() not in SUPPORTED_EXTENSIONS:
                    continue

                target.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                with archive.open(item) as source:
                    with target.open("wb") as output:

                        while chunk := source.read(1024 * 1024):
                            output.write(chunk)

                extracted_files.append({
                    "file": relative_path.as_posix(),
                    "extension": target.suffix.lower(),
                    "size": target.stat().st_size
                })

    except Exception:
        shutil.rmtree(destination, ignore_errors=True)
        raise

    return {
        "repository_id": repo_id,
        "total_files": len(extracted_files),
        "files": extracted_files,
        "repository_path": str(destination)
    }
