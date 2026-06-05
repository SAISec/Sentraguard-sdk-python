"""``/ban-topic`` — banned-topic classification."""

from __future__ import annotations

from typing import List, Optional, Union

from ..models import BanTopicResult
from ._base import AsyncResource, SyncResource, compact


class BanTopic(SyncResource):
    def classify(
        self,
        text: str,
        *,
        custom_topics: Optional[List[str]] = None,
        raw: bool = False,
    ) -> Union[BanTopicResult, dict]:
        """``POST /ban-topic/classify``."""
        body = compact({"text": text, "customTopics": custom_topics})
        data = self._t.request("POST", "/ban-topic/classify", json=body)
        return data if raw else BanTopicResult.from_dict(data)

    def classify_batch(
        self,
        texts: List[str],
        *,
        custom_topics: Optional[List[str]] = None,
        raw: bool = False,
    ) -> Union[List[BanTopicResult], dict]:
        """``POST /ban-topic/classify/batch`` (max 10 texts)."""
        body = compact({"texts": texts, "customTopics": custom_topics})
        data = self._t.request("POST", "/ban-topic/classify/batch", json=body)
        if raw:
            return data
        return [BanTopicResult.from_dict(r) for r in (data or {}).get("results", [])]

    def metrics(self) -> dict:
        return self._t.request("GET", "/ban-topic/metrics")

    def health(self) -> dict:
        return self._t.request("GET", "/ban-topic/health")


class AsyncBanTopic(AsyncResource):
    async def classify(
        self,
        text: str,
        *,
        custom_topics: Optional[List[str]] = None,
        raw: bool = False,
    ) -> Union[BanTopicResult, dict]:
        body = compact({"text": text, "customTopics": custom_topics})
        data = await self._t.request("POST", "/ban-topic/classify", json=body)
        return data if raw else BanTopicResult.from_dict(data)

    async def classify_batch(
        self,
        texts: List[str],
        *,
        custom_topics: Optional[List[str]] = None,
        raw: bool = False,
    ) -> Union[List[BanTopicResult], dict]:
        body = compact({"texts": texts, "customTopics": custom_topics})
        data = await self._t.request("POST", "/ban-topic/classify/batch", json=body)
        if raw:
            return data
        return [BanTopicResult.from_dict(r) for r in (data or {}).get("results", [])]

    async def metrics(self) -> dict:
        return await self._t.request("GET", "/ban-topic/metrics")

    async def health(self) -> dict:
        return await self._t.request("GET", "/ban-topic/health")
