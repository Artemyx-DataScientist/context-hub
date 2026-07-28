"""Context Hub core storage layer. Stdlib only, no external dependencies."""
import json
import os
import re
import uuid
from datetime import datetime, timezone

STATUSES = ("raw", "proposed", "accepted", "rejected")
COLLECTIONS = ("doctrine", "decisions", "research", "sessions")
SLUG_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def validate_slug(slug):
    if not isinstance(slug, str) or not SLUG_RE.match(slug):
        raise ValueError(f"invalid project slug: {slug!r}")
    return slug


class Project:
    def __init__(self, root, slug):
        validate_slug(slug)
        self.slug = slug
        self.dir = os.path.join(root, slug)
        os.makedirs(self.dir, exist_ok=True)
        for c in COLLECTIONS:
            path = self._path(c)
            if not os.path.exists(path):
                self._save(c, [])

    def _path(self, collection):
        if collection not in COLLECTIONS:
            raise ValueError(f"unknown collection: {collection}")
        return os.path.join(self.dir, f"{collection}.json")

    def _load(self, collection):
        with open(self._path(collection), encoding="utf-8") as f:
            return json.load(f)

    def _save(self, collection, data):
        with open(self._path(collection), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add(self, collection, title, body, author="human", sources=None, status="raw"):
        if collection not in COLLECTIONS:
            raise ValueError(f"unknown collection: {collection}")
        if status not in STATUSES:
            raise ValueError(f"unknown status: {status}")
        items = self._load(collection)
        item = {
            "id": f"{collection[:3]}-{uuid.uuid4().hex[:8]}",
            "status": status,
            "author": author,
            "title": title,
            "body": body,
            "sources": sources or [],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "accepted_at": None,
        }
        items.append(item)
        self._save(collection, items)
        return item

    def set_status(self, collection, item_id, status):
        if status not in STATUSES:
            raise ValueError(f"unknown status: {status}")
        items = self._load(collection)
        for it in items:
            if it["id"] == item_id:
                it["status"] = status
                if status == "accepted":
                    it["accepted_at"] = datetime.now(timezone.utc).isoformat()
                self._save(collection, items)
                return it
        raise KeyError(item_id)

    def state(self):
        return {
            "doctrine": [i for i in self._load("doctrine") if i["status"] == "accepted"],
            "decisions": [i for i in self._load("decisions") if i["status"] == "accepted"],
            "open_questions": [i for i in self._load("research") if i["status"] in ("raw", "proposed")],
        }

    def context_pack(self, max_chars=4000):
        s = self.state()
        lines = ["# Context Pack"]
        for sec in ("doctrine", "decisions"):
            lines.append(f"## {sec}")
            for i in s[sec]:
                lines.append(f"- [{i['id']}] {i['title']}: {i['body'][:300]}")
        lines.append("## open_questions")
        for i in s["open_questions"]:
            lines.append(f"- ({i['status']}) [{i['id']}] {i['title']}")
        return "\n".join(lines)[:max_chars]
