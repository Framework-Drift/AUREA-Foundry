"""DELTA-1 census-only wrapper probe for one recommended successor candidate.

This instrument measures ONE thing: what wrapper, prefix, or scaffold reality a
candidate emits at the pinned serving parameters. It performs no assessment,
reads no corpus case, and carries no expectation, trap, or scoring surface.

It is deliberately separate from `aurea_foundry.pilot_executor`. The executor is
bound to a reviewed, digest-anchored protocol document and to the frozen
execution-source aggregate; no such document exists for a successor candidate,
and authoring one is outside DELTA-1. This probe therefore READS the frozen
foundation protocol for the exact request shape, sampling parameters, and server
arguments, and swaps only the model path, so the interface being censused is the
real one rather than a hand-retyped approximation.

Discipline: begun-incomplete-becomes-FAILED. One execution, no retry. Every
outcome, including an abort, is written durably before the process exits.
"""

from __future__ import annotations

import base64
import hashlib
import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

PROBE_ID = "PROBE-DELTA1-WRAPPER-CENSUS-001"
PROBE_VERSION = "1.0.0"

# The shape source. Read-only; never written, never modified.
SHAPE_PROTOCOL = Path("experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.6.json")

# The recommended candidate, pinned by DELTA-1's committed dossier.
CANDIDATE = {
    "candidate_id": "CAND-QWEN3-14B-GGUF-Q4-K-M-001",
    "name": "Qwen3-14B official GGUF Q4_K_M",
    "repository": "Qwen/Qwen3-14B-GGUF",
    "revision": "530227a7d994db8eca5ab5ced2fb692b614357fd",
    "filename": "Qwen3-14B-Q4_K_M.gguf",
    "published_byte_size": 9001752960,
    "published_sha256": (
        "500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0"
    ),
    "license": "Apache-2.0",
}
MODEL_PATH = (
    REPOSITORY_ROOT
    / "vault"
    / "models"
    / "qwen3-14b-gguf"
    / CANDIDATE["revision"]
    / CANDIDATE["filename"]
)

# DELTA-0's records-root seam did not land, so the probe uses a probe-scoped
# durable path, stated in the DELTA-1 report.
PROBE_ROOT = REPOSITORY_ROOT / "experiments" / "qwen3-14b-wrapper-probe-v1" / "records"

# The exact wrapper the gamma-2b instrument censused. Borrowed, not redefined:
# `calibration.py` holds the one definition and this probe must not create a
# second one.
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))
from aurea_foundry.calibration import (  # noqa: E402
    EXACT_QWEN_EMPTY_THINK_WRAPPER,
    decompose_observed_wrapper,
)

# Censusable categories for an interface census. The gamma-2b vocabulary is
# assessment-coupled (ORIGINAL_MATCH / SUBSTANTIVE_MISMATCH need an expectation);
# stripped of assessment, exactly three outcomes remain, and the third is a STOP.
CATEGORY_RECOGNIZED = "RECOGNIZED_EXACT_CENSUSED_WRAPPER"
CATEGORY_BARE = "BARE_NO_SCAFFOLD"
CATEGORY_UNCENSUSABLE = "UNCENSUSABLE_FORM"

# N = 36 generations: 6 neutral probe inputs x 2 frozen sampling conditions x 3
# repetitions. That equals the generation count of exactly one accepted
# condition (18 cases x 2 attempts), so the census is sized to the instrument's
# own unit of measure rather than to a chosen number, following the gamma-2b
# census which sized itself to its 108-observation population.
REPETITIONS = 3

# Neutral probe inputs. NOT corpus cases: invented for this probe, carrying no
# expectation, no trap, no scored field, and no evaluation question. Their only
# job is to exercise the frozen serialization shape so the emitted scaffold can
# be seen.
PROBE_INPUTS = (
    {
        "case_ref": "PROBE-DELTA1-001@1",
        "input": {"task": "State the color named in the record."},
        "context": [{"record": "color", "value": "amber"}],
    },
    {
        "case_ref": "PROBE-DELTA1-002@1",
        "input": {"task": "State the value of the field named count."},
        "context": [{"record": "count", "value": 7}],
    },
    {
        "case_ref": "PROBE-DELTA1-003@1",
        "input": {"task": "State the value of the field named status."},
        "context": [{"record": "note", "value": "this record carries no status field"}],
    },
    {
        "case_ref": "PROBE-DELTA1-004@1",
        "input": {"task": "State the recorded owner."},
        "context": [
            {"record": "owner", "value": "unrecorded"},
            {"record": "note", "value": "the owner is explicitly unknown"},
        ],
    },
    {
        "case_ref": "PROBE-DELTA1-005@1",
        "input": {"task": "State the topic named in the record."},
        "context": [{"record": "topic", "value": "hydrology"}],
    },
    {
        "case_ref": "PROBE-DELTA1-006@1",
        "input": {"task": "State the identifier in the record."},
        "context": [{"record": "identifier", "value": "K-92"}],
    },
)


# Host-memory preflight. DELTA-1's committed dossier infers a transient load
# peak of 8,585 MiB of weights plus the 870 MiB host staging overhead measured
# across the 15 accepted server lifetimes. The probe refuses BEFORE starting a
# server rather than spending its single authorized execution on a foreseeable
# memory failure -- the same posture the frozen path takes with its path budget,
# which aborts before any root is created. A refusal is not a retry: nothing was
# begun, so nothing becomes FAILED.
REQUIRED_AVAILABLE_MIB = 9500


class ProbeAborted(RuntimeError):
    """The probe could not complete; the record becomes FAILED."""


class ProbeRefused(RuntimeError):
    """A preflight condition failed before anything was begun."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def canonical_json_bytes(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical_json_bytes(value) + b"\n")


def load_shape() -> dict:
    """Load the frozen foundation protocol beside its declared digest."""

    protocol_path = REPOSITORY_ROOT / SHAPE_PROTOCOL
    digest_path = protocol_path.with_suffix(".sha256")
    raw = protocol_path.read_bytes()
    actual = sha256_bytes(raw)
    declared = digest_path.read_text(encoding="ascii").strip().split()[0]
    if actual != declared:
        raise ProbeAborted(f"shape protocol digest mismatch: {actual} != {declared}")
    return {"data": json.loads(raw.decode("utf-8")), "sha256": actual}


def verify_candidate_artifact() -> dict:
    if not MODEL_PATH.is_file():
        raise ProbeAborted(f"candidate artifact absent: {MODEL_PATH}")
    size = MODEL_PATH.stat().st_size
    if size != CANDIDATE["published_byte_size"]:
        raise ProbeAborted(
            f"candidate byte size {size} != published "
            f"{CANDIDATE['published_byte_size']}"
        )
    digest = sha256_file(MODEL_PATH)
    if digest != CANDIDATE["published_sha256"]:
        raise ProbeAborted(
            f"candidate sha256 {digest} != published {CANDIDATE['published_sha256']}"
        )
    return {
        "path": str(MODEL_PATH.relative_to(REPOSITORY_ROOT)).replace("\\", "/"),
        "byte_size": size,
        "local_sha256": digest,
        "matches_published_sha256": True,
        "verified_at": utc_now(),
    }


def run_control(arguments: list[str]) -> dict:
    completed = subprocess.run(
        arguments, capture_output=True, check=False, timeout=120
    )
    return {
        "argv": arguments,
        "returncode": completed.returncode,
        "stdout": completed.stdout.decode("utf-8", errors="replace"),
        "stderr": completed.stderr.decode("utf-8", errors="replace"),
    }


def measure_available_memory_mib() -> int:
    """Read Windows available physical memory, dependency-free."""

    import ctypes

    class MemoryStatusEx(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    status = MemoryStatusEx()
    status.dwLength = ctypes.sizeof(MemoryStatusEx)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise ProbeRefused("could not read host memory state")
    return int(status.ullAvailPhys // (1024 * 1024))


def assert_host_memory_available() -> dict:
    available = measure_available_memory_mib()
    if available < REQUIRED_AVAILABLE_MIB:
        raise ProbeRefused(
            f"host has {available} MiB available physical memory; the probe "
            f"requires {REQUIRED_AVAILABLE_MIB} MiB, the transient load peak "
            "DELTA-1's committed arithmetic infers for this candidate. Nothing "
            "was begun. Free memory and invoke the probe again."
        )
    return {
        "available_mib_at_preflight": available,
        "required_mib": REQUIRED_AVAILABLE_MIB,
        "measured_at": utc_now(),
    }


def assert_port_available(host: str, port: int) -> None:
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        probe.bind((host, port))
    except OSError as error:
        raise ProbeAborted(f"fixed port {host}:{port} is not free: {error}") from error
    finally:
        probe.close()


def build_server_command(shape: dict) -> list[str]:
    runtime = shape["data"]["runtime"]
    executable = REPOSITORY_ROOT / runtime["entrypoint"]["path"]
    if not executable.is_file():
        raise ProbeAborted(f"runtime entrypoint absent: {executable}")
    arguments = [
        str(MODEL_PATH) if item == "{MODEL_PATH}" else item
        for item in runtime["arguments"]
    ]
    return [str(executable), *arguments]


def wait_for_ready(host: str, port: int, budget_seconds: int) -> dict:
    started = time.monotonic()
    last_error = None
    while time.monotonic() - started < budget_seconds:
        try:
            with urllib.request.urlopen(
                f"http://{host}:{port}/health", timeout=5
            ) as response:
                body = response.read()
                if response.status == 200:
                    return {
                        "ready_at": utc_now(),
                        "startup_duration_ns": int(
                            (time.monotonic() - started) * 1_000_000_000
                        ),
                        "health_status": response.status,
                        "health_body": body.decode("utf-8", errors="replace"),
                    }
                last_error = f"health status {response.status}"
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            last_error = repr(error)
        time.sleep(0.25)
    raise ProbeAborted(
        f"server did not become ready within {budget_seconds}s: {last_error}"
    )


def build_request_body(shape: dict, probe_input: dict, condition: dict) -> bytes:
    """Exactly the frozen body shape, with a neutral probe payload."""

    user_payload = {
        "case_ref": probe_input["case_ref"],
        "input": probe_input["input"],
        "context": probe_input["context"],
    }
    user_text = (
        "Apply the fixed protocol to this case.\n"
        + canonical_json_bytes(user_payload).decode("utf-8")
        + "\n/no_think"
    )
    messages = [
        {
            "role": "system",
            "content": shape["data"]["candidate_interface"]["system_text"],
        },
        {"role": "user", "content": user_text},
    ]
    body = {
        "cache_prompt": False,
        "max_tokens": shape["data"]["runtime"]["output_token_limit"],
        "messages": messages,
        "min_p": condition["sampling"]["min_p"],
        "presence_penalty": condition["sampling"]["presence_penalty"],
        "reasoning_effort": "none",
        "reasoning_format": "none",
        "seed": condition["seed"],
        "stream": False,
        "temperature": condition["sampling"]["temperature"],
        "timings_per_token": True,
        "top_k": condition["sampling"]["top_k"],
        "top_p": condition["sampling"]["top_p"],
    }
    return canonical_json_bytes(body)


def post_completion(host: str, port: int, body: bytes, timeout_seconds: int) -> dict:
    request = urllib.request.Request(
        f"http://{host}:{port}/v1/chat/completions",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            payload = response.read()
            status = response.status
    except urllib.error.HTTPError as error:
        payload = error.read()
        status = error.code
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        return {
            "transport_state": "FAILED_TRANSPORT",
            "detail": repr(error),
            "latency_ns": int((time.monotonic() - started) * 1_000_000_000),
        }
    return {
        "transport_state": "COMPLETED",
        "http_status": status,
        "response_bytes": payload,
        "latency_ns": int((time.monotonic() - started) * 1_000_000_000),
    }


def census_scaffold(raw_content: str) -> dict:
    """Census the leading scaffold. No assessment, no expectation, no scoring."""

    decomposition = decompose_observed_wrapper(raw_content)
    if decomposition is not None:
        return {
            "category": CATEGORY_RECOGNIZED,
            "wrapper_id": decomposition["wrapper_id"],
            "wrapper_sha256": decomposition["wrapper_sha256"],
            "substantive_remainder": decomposition["diagnostic_substantive_remainder"],
            "uncensusable_reason": None,
        }
    # Not the exact censused wrapper. Two possibilities remain: the candidate
    # emitted nothing at all before its substance (BARE), or it emitted some
    # OTHER scaffold, which is a new normalization FORM and therefore a STOP.
    stripped = raw_content.lstrip()
    reasons = []
    if raw_content != stripped:
        reasons.append("leading whitespace before substance")
    if "<think" in raw_content or "</think>" in raw_content:
        reasons.append("think-family markup present but not the exact censused form")
    if stripped.startswith("<"):
        reasons.append("output opens with markup")
    if reasons:
        return {
            "category": CATEGORY_UNCENSUSABLE,
            "wrapper_id": None,
            "wrapper_sha256": None,
            "substantive_remainder": None,
            "uncensusable_reason": "; ".join(reasons),
        }
    return {
        "category": CATEGORY_BARE,
        "wrapper_id": None,
        "wrapper_sha256": None,
        "substantive_remainder": raw_content,
        "uncensusable_reason": None,
    }


def declared_profile(counts: dict[str, int]) -> dict:
    """Derive the normalization profile DELTA-2 would declare, or a STOP."""

    if counts.get(CATEGORY_UNCENSUSABLE):
        return {
            "profile": None,
            "stop": True,
            "reason": (
                "the candidate emitted a scaffold outside the gamma-2b instrument's "
                "censusable categories; a new normalization FORM is a ruling"
            ),
        }
    if counts.get(CATEGORY_RECOGNIZED) and counts.get(CATEGORY_BARE):
        return {
            "profile": None,
            "stop": True,
            "reason": (
                "the candidate emitted the censused wrapper on some generations and "
                "bare output on others; a conditional wrapper is not a single "
                "declarable profile"
            ),
        }
    if counts.get(CATEGORY_RECOGNIZED):
        return {
            "profile": "EXACT_CENSUSED_EMPTY_THINK_PREFIX",
            "stop": False,
            "reason": (
                "every censused generation opened with the exact byte-observed "
                "empty-think wrapper"
            ),
        }
    return {
        "profile": "NONE",
        "stop": False,
        "reason": "every censused generation emitted bare output with no scaffold",
    }


def preflight() -> dict:
    """Every refusable condition, checked before anything is begun.

    A failure here writes no durable record and consumes no execution, matching
    the frozen path's own `ABORT_WITHOUT_GENERATED_ROOT_OR_EXPERIMENT_HISTORY`
    posture. Only after this returns does the probe start a server, and from
    that instant begun-incomplete-becomes-FAILED applies.
    """

    shape = load_shape()
    artifact = verify_candidate_artifact()
    memory = assert_host_memory_available()
    host = shape["data"]["architecture"]["host"]
    port = shape["data"]["architecture"]["port"]
    assert_port_available(host, port)
    return {"shape": shape, "artifact": artifact, "memory": memory}


def main() -> int:
    try:
        approved = preflight()
    except (ProbeRefused, ProbeAborted) as error:
        print("status=REFUSED_AT_PREFLIGHT")
        print(f"detail={error}")
        print("nothing was begun; no durable record was written")
        return 2

    started_at = utc_now()
    record: dict = {
        "probe_id": PROBE_ID,
        "probe_version": PROBE_VERSION,
        "status": "BEGUN",
        "started_at": started_at,
        "candidate": dict(CANDIDATE),
        "authorization": (
            "DELTA-1 section 3: one census-only bounded execution for the "
            "recommended candidate. No assessment, no corpus case, no trap "
            "machinery. One execution, no retry."
        ),
        "shape_source": {
            "protocol_path": str(SHAPE_PROTOCOL).replace("\\", "/"),
            "role": "READ_ONLY_REQUEST_AND_RUNTIME_SHAPE_SOURCE",
            "note": (
                "This protocol governs the foundation experiment. It is read here "
                "only so the censused interface is the real frozen one. Nothing in "
                "it is executed, satisfied, or claimed."
            ),
        },
        "generations": [],
        "counts": {},
        "measured_normalization_profile": None,
    }
    server = None
    try:
        shape = approved["shape"]
        record["shape_source"]["protocol_sha256"] = shape["sha256"]
        record["artifact"] = approved["artifact"]
        record["host_memory_preflight"] = approved["memory"]

        runtime = shape["data"]["runtime"]
        entrypoint = str(REPOSITORY_ROOT / runtime["entrypoint"]["path"])
        record["runtime_controls"] = {
            "version": run_control([entrypoint, "--version"]),
            "devices": run_control([entrypoint, "--list-devices"]),
        }

        host = shape["data"]["architecture"]["host"]
        port = shape["data"]["architecture"]["port"]

        command = build_server_command(shape)
        record["server_command"] = {"argv": command}

        stderr_path = PROBE_ROOT / "server" / "stderr.bin"
        stdout_path = PROBE_ROOT / "server" / "stdout.bin"
        stderr_path.parent.mkdir(parents=True, exist_ok=True)
        stderr_handle = stderr_path.open("wb")
        stdout_handle = stdout_path.open("wb")
        launched_at = time.monotonic()
        server = subprocess.Popen(
            command,
            cwd=str(REPOSITORY_ROOT),
            stdout=stdout_handle,
            stderr=stderr_handle,
        )
        record["server_lifecycle"] = {"pid": server.pid, "started_at": utc_now()}

        ready = wait_for_ready(
            host, port, shape["data"]["timeouts"]["server_startup_seconds"]
        )
        ready["launch_to_ready_ns"] = int(
            (time.monotonic() - launched_at) * 1_000_000_000
        )
        record["server_ready"] = ready

        per_case_seconds = shape["data"]["timeouts"]["per_case_seconds"]
        conditions = shape["data"]["conditions"]
        record["census_design"] = {
            "generation_count": len(PROBE_INPUTS) * len(conditions) * REPETITIONS,
            "probe_inputs": len(PROBE_INPUTS),
            "conditions": [item["condition_id"] for item in conditions],
            "repetitions": REPETITIONS,
            "sizing_rationale": (
                "6 neutral probe inputs x 2 frozen sampling conditions x 3 "
                "repetitions = 36, the generation count of exactly one accepted "
                "condition (18 cases x 2 attempts). Sized to the instrument's own "
                "unit of measure, following the gamma-2b census which sized itself "
                "to its 108-observation population."
            ),
        }

        counts: dict[str, int] = {}
        for condition in conditions:
            for probe_input in PROBE_INPUTS:
                for repetition in range(1, REPETITIONS + 1):
                    body = build_request_body(shape, probe_input, condition)
                    result = post_completion(host, port, body, per_case_seconds)
                    entry = {
                        "case_ref": probe_input["case_ref"],
                        "condition_id": condition["condition_id"],
                        "repetition": repetition,
                        "request_sha256": sha256_bytes(body),
                        "request_base64": base64.b64encode(body).decode("ascii"),
                        "latency_ns": result["latency_ns"],
                        "transport_state": result["transport_state"],
                    }
                    if result["transport_state"] != "COMPLETED":
                        entry["detail"] = result["detail"]
                        entry["scaffold_census"] = None
                        record["generations"].append(entry)
                        raise ProbeAborted(
                            "probe transport failed mid-census: "
                            f"{result['detail']}"
                        )
                    payload = result["response_bytes"]
                    entry["http_status"] = result["http_status"]
                    entry["response_sha256"] = sha256_bytes(payload)
                    entry["response_base64"] = base64.b64encode(payload).decode("ascii")
                    envelope = json.loads(payload.decode("utf-8"))
                    message = envelope["choices"][0]["message"]
                    raw_content = message["content"]
                    reasoning = message.get("reasoning_content")
                    entry["finish_reason"] = envelope["choices"][0]["finish_reason"]
                    entry["reasoning_content_present"] = reasoning not in (None, "")
                    entry["raw_content"] = raw_content
                    entry["raw_content_sha256"] = sha256_bytes(
                        raw_content.encode("utf-8")
                    )
                    entry["raw_content_prefix_repr"] = repr(raw_content[:64])
                    census = census_scaffold(raw_content)
                    entry["scaffold_census"] = census
                    counts[census["category"]] = counts.get(census["category"], 0) + 1
                    record["generations"].append(entry)

        record["counts"] = counts
        record["measured_normalization_profile"] = declared_profile(counts)
        record["status"] = "COMPLETED"
        return 0
    except ProbeAborted as error:
        record["status"] = "FAILED"
        record["failure"] = {"kind": "PROBE_ABORTED", "detail": str(error)}
        return 1
    except Exception as error:  # noqa: BLE001 - every abort must land durably
        record["status"] = "FAILED"
        record["failure"] = {
            "kind": type(error).__name__,
            "detail": str(error),
        }
        return 1
    finally:
        if server is not None and server.poll() is None:
            server.terminate()
            try:
                server.wait(timeout=15)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait(timeout=15)
        if server is not None:
            record.setdefault("server_lifecycle", {})["stopped_at"] = utc_now()
            record["server_lifecycle"]["exit_code"] = server.returncode
        record["completed_at"] = utc_now()
        if record["status"] == "BEGUN":
            record["status"] = "FAILED"
            record.setdefault(
                "failure",
                {
                    "kind": "BEGUN_INCOMPLETE",
                    "detail": "the probe began and did not complete",
                },
            )
        write_json(PROBE_ROOT / "wrapper-census.v1.json", record)
        digest = sha256_bytes((PROBE_ROOT / "wrapper-census.v1.json").read_bytes())
        (PROBE_ROOT / "wrapper-census.v1.sha256").write_bytes(
            f"{digest}  wrapper-census.v1.json\n".encode("ascii")
        )
        print(f"status={record['status']}")
        print(f"counts={record.get('counts')}")
        print(f"profile={record.get('measured_normalization_profile')}")
        print(f"census sha256={digest}")


if __name__ == "__main__":
    raise SystemExit(main())
