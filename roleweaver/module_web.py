"""Authenticated dashboard routes for read-only import and reviewed conversion."""

import json
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from . import http_security
from .module_jobs import UPLOAD_LIMIT


def get(handler, app):
    parsed = urlparse(handler.path)
    if parsed.path == "/module-conversion.js":
        handler.respond(
            200,
            (Path(__file__).parent / "static/module-conversion.js").read_bytes(),
            "application/javascript; charset=utf-8",
        )
        return True
    if not parsed.path.startswith("/api/module-import"):
        return False
    query = {key: values[0] for key, values in parse_qs(parsed.query).items()}
    manager = app.module_imports
    try:
        if parsed.path == "/api/module-imports":
            data = dict(imports=manager.list(), limit_bytes=UPLOAD_LIMIT)
        elif parsed.path == "/api/module-import/status":
            data = manager.status(query.get("id"))
        elif parsed.path in (
            "/api/module-import/report",
            "/api/module-import/review",
            "/api/module-import/scripts",
        ):
            data = manager.read(
                query.get("id"), parsed.path.rsplit("/", 1)[1] + ".json"
            )
        elif parsed.path == "/api/module-import/download":
            ident = query.get("id")
            status = manager.status(ident)
            name = status.get("export", "")
            import re

            if not re.fullmatch(r"export-[0-9a-f]{12}\.zip", name):
                raise ValueError("Export a review bundle first")
            path = manager.folder(ident) / name
            handler.send_response(200)
            handler.send_header("Content-Type", "application/zip")
            handler.send_header("Content-Length", str(path.stat().st_size))
            handler.send_header(
                "Content-Disposition",
                'attachment; filename="roleweaver-pw-conversion.zip"',
            )
            handler.send_header("Cache-Control", "no-store")
            handler.send_header("X-Content-Type-Options", "nosniff")
            handler.end_headers()
            with path.open("rb") as source:
                while chunk := source.read(1024 * 1024):
                    handler.wfile.write(chunk)
            return True
        else:
            raise ValueError("Unknown module import operation")
        handler.respond(200, data)
    except (ValueError, FileNotFoundError, KeyError) as exc:
        handler.respond(400, {"error": str(exc)})
    return True


def upload(handler, app):
    parsed = urlparse(handler.path)
    if parsed.path != "/api/module-import/upload":
        return False
    try:
        if (
            not handler.allowed()
            or handler.headers.get("Content-Type") != "application/octet-stream"
        ):
            raise ValueError("Use the module upload control")
        query = {key: values[0] for key, values in parse_qs(parsed.query).items()}
        length = http_security.body_length(handler.headers, UPLOAD_LIMIT)
        config = {
            key: query[key]
            for key in (
                "game_root",
                "user_dir",
                "content_root",
                "source_dir",
                "analysis_bundle_root",
                "area_scope",
                "blueprint_scope",
                "npc_filter",
            )
            if query.get(key)
        }
        result = app.module_imports.create(
            query.get("name", ""), http_security.body_chunks(handler, length), config
        )
        handler.respond(202, result)
    except (ValueError, OSError) as exc:
        handler.respond(400, {"error": str(exc)})
    return True


def post(handler, app, body):
    if not handler.path.startswith("/api/module-import/"):
        return False
    manager = app.module_imports
    try:
        operation = handler.path.rsplit("/", 1)[1]
        if operation == "path":
            result = manager.import_path(body)
        elif operation == "save":
            result = manager.save(body.get("id"), body.get("review"))
        elif operation == "apply":
            result = manager.apply(body.get("id"), body.get("revision"))
        elif operation in ("analyse", "export"):
            result = manager.run(body.get("id"), operation)
        else:
            raise ValueError("Unknown module import operation")
        handler.respond(200, result)
    except (ValueError, OSError, KeyError) as exc:
        handler.respond(400, {"error": str(exc)})
    return True
