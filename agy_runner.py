"""Isolated agy --print execution and judge JSON validation helpers."""

import json
import re
import subprocess
import tempfile
import time

ISOLATION_SETTINGS = json.dumps({
    "agentMode": "",
    "toolPermission": "strict",
    "allowNonWorkspaceAccess": False,
    "enableTerminalSandbox": True,
    "disableSlashCommands": True,
    "permissions": {
        "deny": [
            "read_file(*)",
            "write_file(*)",
            "read_url(*)",
            "execute_url(*)",
            "download_url(*)",
            "command(*)",
            "unsandboxed(*)",
            "mcp(*)",
        ]
    },
})

FATAL_MARKERS = (
    "authentication required",
    "not authenticated",
    "unauthenticated",
    "unauthorized",
    "quota",
    "rate limit",
    "resource_exhausted",
    "too many requests",
    "429",
    "credit",
)

JUDGE_SCHEMA = {
    "score": int,
    "meaning_preserved": bool,
    "names_ok": bool,
    "numbers_ok": bool,
    "negation_ok": bool,
    "invented": bool,
    "cosine_sim": (int, float),
    "levenshtein_sim": (int, float),
    "reason": str,
}


class QuotaOrAuthError(RuntimeError):
    """Raised when agy reports an authentication or quota/rate-limit error."""


def _is_fatal_message(text: str) -> bool:
    lower = text.lower()
    return any(marker in lower for marker in FATAL_MARKERS)


def run_isolated_agy(model: str, prompt: str, label: str) -> dict:
    """Run one fresh isolated agy --print call and return raw + parsed output."""
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix=f"agy_{label}_") as tmpdir:
        cmd = [
            "agy",
            "--model", model,
            "--new-project",
            "--disable-slash-commands",
            "--sandbox",
            "--output-format", "json",
            "--settings", ISOLATION_SETTINGS,
            f"--print={prompt}",
        ]
        proc = subprocess.run(cmd, cwd=tmpdir, capture_output=True, text=True, check=False)
    wall = round(time.monotonic() - t0, 3)

    combined = f"{proc.stderr}\n{proc.stdout}"
    if proc.returncode != 0:
        if _is_fatal_message(combined):
            raise QuotaOrAuthError(f"{label} quota/auth failure ({proc.returncode}): {combined.strip()}")
        raise RuntimeError(f"{label} failed ({proc.returncode}): {combined.strip()}")

    envelope = json.loads(proc.stdout)
    if envelope.get("status") != "SUCCESS":
        err = envelope.get("error") or proc.stderr or proc.stdout
        if _is_fatal_message(str(err)):
            raise QuotaOrAuthError(f"{label} quota/auth failure: {err}")
        raise RuntimeError(f"{label} status={envelope.get('status')}: {err}")

    return {
        "envelope": envelope,
        "raw_stdout": proc.stdout,
        "raw_stderr": proc.stderr,
        "wall_seconds": wall,
    }


def parse_and_validate_judge(raw_response: str) -> dict:
    """Parse and validate the QA judge JSON verdict."""
    cleaned = raw_response.strip()
    match = re.match(r"^```(?:json)?\s*\n(.*?)\n```\s*$", cleaned, re.DOTALL)
    if match:
        cleaned = match.group(1).strip()
    verdict = json.loads(cleaned)
    if not isinstance(verdict, dict):
        raise ValueError("Judge output is not a JSON object")
    if set(verdict.keys()) != set(JUDGE_SCHEMA.keys()):
        raise ValueError(f"Judge keys mismatch: {sorted(verdict.keys())}")

    for key, expected in JUDGE_SCHEMA.items():
        val = verdict[key]
        if key == "score":
            if isinstance(val, bool) or not isinstance(val, int) or not (1 <= val <= 5):
                raise ValueError(f"Invalid score: {val!r}")
        elif expected == (int, float):
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                raise ValueError(f"Invalid numeric field {key}: {val!r}")
        elif not isinstance(val, expected):
            raise ValueError(f"Invalid field {key}: {val!r}")
    if "\n" in verdict["reason"].strip():
        raise ValueError("Judge reason must be single-line")
    return verdict
