import json
from datetime import datetime, timezone
from pathlib import Path

AUDIT_FILE = Path("audit.log")
print(f"Audit log file: {AUDIT_FILE.resolve()}" )
def write_audit(doc_id: str, doc_type: str, route: str, reasons: list[str], extra: dict | None = None):
    print(f"Writing audit log: doc_id={doc_id}, doc_type={doc_type}, route={route}, reasons={reasons}, extra={extra}")  
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "doc_id": doc_id,
        "doc_type": doc_type,
        "route": route,
        "reasons": reasons,
    }
    if extra:
        entry.update(extra)
    with AUDIT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")