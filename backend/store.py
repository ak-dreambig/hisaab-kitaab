"""In-memory conversation store.

Simple by design: no database yet. The React UI needs history (sidebar,
GET /api/v1/conversations), and each ask turn saves its question, answer,
sources, calculations and rate card. Everything is lost on restart;
that is acceptable for this stage and is stated in the README.
"""
import threading
import uuid
from datetime import datetime, timezone

# RLock, not Lock: save_turn() used to call create_conversation() while
# holding this lock, and a plain Lock is not re-entrant, so the same
# thread deadlocked itself. That froze the uvicorn event loop (save_turn
# runs on it) and the whole server stopped answering, 2026-12-01.
# save_turn() is also restructured below to never nest the calls, so
# the RLock is defence in depth, not the only fix.
_lock = threading.RLock()
_conversations = {}


def _now():
    return datetime.now(timezone.utc).isoformat()


def create_conversation(title=None):
    cid = str(uuid.uuid4())
    now = _now()
    conv = {
        "id": cid,
        "title": title or "New conversation",
        "created_at": now,
        "updated_at": now,
        "messages": [],
    }
    with _lock:
        _conversations[cid] = conv
    return conv


def get_conversation(cid):
    with _lock:
        return _conversations.get(cid)


def list_conversations():
    with _lock:
        convs = sorted(_conversations.values(),
                       key=lambda c: c["updated_at"], reverse=True)
    return [{
        "id": c["id"],
        "title": c["title"],
        "created_at": c["created_at"],
        "updated_at": c["updated_at"],
        "message_count": len(c["messages"]),
    } for c in convs]


def rename_conversation(cid, title):
    with _lock:
        conv = _conversations.get(cid)
        if conv is None:
            return None
        conv["title"] = title
        conv["updated_at"] = _now()
        return conv


def delete_conversation(cid):
    with _lock:
        return _conversations.pop(cid, None) is not None


def save_turn(cid, question, result):
    """Save one ask turn (user question + assistant answer) to a
    conversation, creating the conversation when cid is None.
    Returns the conversation id.

    The get-or-create happens BEFORE taking the lock: the old version
    called create_conversation() (which takes the lock) from inside
    this function's `with _lock` block, deadlocking the calling thread.
    """
    if cid is None or get_conversation(cid) is None:
        cid = create_conversation()["id"]
    with _lock:
        conv = _conversations[cid]
        now = _now()
        conv["messages"].append({
            "role": "user",
            "content": question,
            "sources": [],
            "calculations": [],
            "rate_card": None,
            "mode": None,
            "created_at": now,
        })
        conv["messages"].append({
            "role": "assistant",
            "content": result["answer"],
            "sources": result.get("sources", []),
            "calculations": result.get("calculations", []),
            "rate_card": result.get("rate_card"),
            "mode": result.get("mode"),
            "created_at": now,
        })
        if conv["title"] == "New conversation":
            conv["title"] = (question[:60] + "...") if len(question) > 60 else question
        conv["updated_at"] = now
        return cid
