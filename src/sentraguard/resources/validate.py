"""``/validate`` — the core enforcement endpoints (text, image, pdf, batch, stats)."""

from __future__ import annotations

import base64
import mimetypes
import os
from typing import Any, List, Optional, Union

from ..models import CheckResult
from ._base import AsyncResource, SyncResource, compact

PathLike = Union[str, "os.PathLike[str]"]


def _text_body(
    input_value: str,
    *,
    url: Optional[str],
    session_id: Optional[str],
    input_length: Optional[int],
    user_agent: Optional[str],
    page_title: Optional[str],
    referrer: Optional[str],
    conversation_context: Optional[Any],
    timestamp: Optional[str],
) -> dict:
    return compact(
        {
            "inputValue": input_value,
            "url": url,
            "sessionId": session_id,
            "inputLength": input_length if input_length is not None else len(input_value),
            "userAgent": user_agent,
            "pageTitle": page_title,
            "referrer": referrer,
            "conversationContext": conversation_context,
            "timestamp": timestamp,
        }
    )


def _read_file(file: Union[PathLike, bytes], file_name: Optional[str], mime_type: Optional[str]):
    if isinstance(file, (bytes, bytearray)):
        data = bytes(file)
        name = file_name or "upload.bin"
    else:
        path = os.fspath(file)
        with open(path, "rb") as fh:
            data = fh.read()
        name = file_name or os.path.basename(path)
    mt = mime_type or mimetypes.guess_type(name)[0] or "application/octet-stream"
    b64 = base64.b64encode(data).decode("ascii")
    return name, mt, b64, len(data)


def _file_body(file: Union[PathLike, bytes], file_name, mime_type, session_id, url) -> tuple:
    name, mt, b64, size = _read_file(file, file_name, mime_type)
    body = compact(
        {
            "file": b64,
            "fileName": name,
            "mimeType": mt,
            "size": size,
            "sessionId": session_id,
            "url": url,
        }
    )
    return body, mt


def _route_for_mime(mime_type: str) -> str:
    return "pdf" if "pdf" in mime_type.lower() else "image"


class Validate(SyncResource):
    def text(
        self,
        input_value: str,
        *,
        url: Optional[str] = None,
        session_id: Optional[str] = None,
        input_length: Optional[int] = None,
        user_agent: Optional[str] = None,
        page_title: Optional[str] = None,
        referrer: Optional[str] = None,
        conversation_context: Optional[Any] = None,
        timestamp: Optional[str] = None,
        raw: bool = False,
    ) -> Union[CheckResult, dict]:
        """Validate a text prompt. ``POST /validate``."""
        body = _text_body(
            input_value,
            url=url,
            session_id=session_id,
            input_length=input_length,
            user_agent=user_agent,
            page_title=page_title,
            referrer=referrer,
            conversation_context=conversation_context,
            timestamp=timestamp,
        )
        data = self._t.request("POST", "/validate", json=body)
        return data if raw else CheckResult.from_dict(data)

    def file(
        self,
        file: Union[PathLike, bytes],
        *,
        file_name: Optional[str] = None,
        mime_type: Optional[str] = None,
        session_id: Optional[str] = None,
        url: Optional[str] = None,
        raw: bool = False,
    ) -> Union[CheckResult, dict]:
        """Validate a file, auto-routing to ``/validate/pdf`` or ``/validate/image``."""
        body, mt = _file_body(file, file_name, mime_type, session_id, url)
        route = _route_for_mime(mt)
        data = self._t.request("POST", f"/validate/{route}", json=body)
        return data if raw else CheckResult.from_dict(data)

    def image(self, file, **kwargs) -> Union[CheckResult, dict]:
        body, _ = _file_body(
            file,
            kwargs.get("file_name"),
            kwargs.get("mime_type"),
            kwargs.get("session_id"),
            kwargs.get("url"),
        )
        data = self._t.request("POST", "/validate/image", json=body)
        return data if kwargs.get("raw") else CheckResult.from_dict(data)

    def pdf(self, file, **kwargs) -> Union[CheckResult, dict]:
        body, _ = _file_body(
            file,
            kwargs.get("file_name"),
            kwargs.get("mime_type") or "application/pdf",
            kwargs.get("session_id"),
            kwargs.get("url"),
        )
        data = self._t.request("POST", "/validate/pdf", json=body)
        return data if kwargs.get("raw") else CheckResult.from_dict(data)

    def batch(self, inputs: List[Any], *, raw: bool = False) -> Any:
        """Validate up to 10 inputs in one call. ``POST /validate/batch``."""
        data = self._t.request("POST", "/validate/batch", json={"inputs": inputs})
        if raw:
            return data
        results = (data or {}).get("results", [])
        return [CheckResult.from_dict(r) for r in results]

    def stats(self) -> dict:
        """``GET /validate/stats``."""
        return self._t.request("GET", "/validate/stats")


class AsyncValidate(AsyncResource):
    async def text(
        self,
        input_value: str,
        *,
        url: Optional[str] = None,
        session_id: Optional[str] = None,
        input_length: Optional[int] = None,
        user_agent: Optional[str] = None,
        page_title: Optional[str] = None,
        referrer: Optional[str] = None,
        conversation_context: Optional[Any] = None,
        timestamp: Optional[str] = None,
        raw: bool = False,
    ) -> Union[CheckResult, dict]:
        body = _text_body(
            input_value,
            url=url,
            session_id=session_id,
            input_length=input_length,
            user_agent=user_agent,
            page_title=page_title,
            referrer=referrer,
            conversation_context=conversation_context,
            timestamp=timestamp,
        )
        data = await self._t.request("POST", "/validate", json=body)
        return data if raw else CheckResult.from_dict(data)

    async def file(
        self,
        file: Union[PathLike, bytes],
        *,
        file_name: Optional[str] = None,
        mime_type: Optional[str] = None,
        session_id: Optional[str] = None,
        url: Optional[str] = None,
        raw: bool = False,
    ) -> Union[CheckResult, dict]:
        body, mt = _file_body(file, file_name, mime_type, session_id, url)
        route = _route_for_mime(mt)
        data = await self._t.request("POST", f"/validate/{route}", json=body)
        return data if raw else CheckResult.from_dict(data)

    async def batch(self, inputs: List[Any], *, raw: bool = False) -> Any:
        data = await self._t.request("POST", "/validate/batch", json={"inputs": inputs})
        if raw:
            return data
        results = (data or {}).get("results", [])
        return [CheckResult.from_dict(r) for r in results]

    async def stats(self) -> dict:
        return await self._t.request("GET", "/validate/stats")
