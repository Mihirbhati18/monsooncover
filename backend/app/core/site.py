"""Serves the built frontend from the API server, so one container is enough."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse


def mount_site(app: FastAPI, dist: Path) -> None:
    root = dist.resolve()

    @app.get("/{path:path}", include_in_schema=False)
    def site(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")
        requested = (root / path).resolve()
        if requested.is_relative_to(root) and requested.is_file():
            return FileResponse(requested)
        if path.startswith("assets/"):
            raise HTTPException(status_code=404, detail="Not Found")
        # Any other address is a page inside the single-page app.
        return FileResponse(root / "index.html", headers={"Cache-Control": "no-cache"})
