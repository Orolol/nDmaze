"""Frozen manifests and append-only visible transcripts for reproducible runs."""

from datetime import datetime, timezone
from dataclasses import fields
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import platform

from . import __version__
from .analysis import analyze_probes, report_markdown, scorer_for
from .probes import POSE_PROMPT, POSE_SCHEMA, ProbeCase, ProbePlan, digest
from .providers import Backend, BackendError
from .renderer import RENDERER_VERSION


def source_manifest() -> dict:
    root = Path(__file__).parent
    return {path.name: digest(path.read_text()) for path in sorted(root.glob("*.py"))}


class Journal:
    def __init__(self, directory: Path, manifest: dict):
        # Never overwrite a previous experiment, including partial runs.
        directory.mkdir(parents=True, exist_ok=False)
        self.directory = directory
        self.manifest = manifest
        with (directory / "manifest.json").open("x") as file:
            json.dump(manifest, file, ensure_ascii=False, indent=2)
            file.write("\n")
        self.rows: list[dict] = []

    def append(self, row: dict) -> None:
        with (self.directory / "trials.jsonl").open("a") as file:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
            file.flush()
        self.rows.append(row)

    def write_report(self, report: dict, markdown: str) -> None:
        with (self.directory / "report.json").open("w") as file:
            json.dump(report, file, ensure_ascii=False, indent=2)
            file.write("\n")
        (self.directory / "report.md").write_text(markdown)

    def record_abort(self, error: BaseException) -> dict:
        abort = {"type": type(error).__name__,
                 "reason": str(error) if isinstance(error, BackendError) else "Local failure or interruption"}
        cause = error.__context__
        if cause is not None:
            abort["cause_type"] = type(cause).__name__
            transport_reason = getattr(cause, "reason", None)
            if transport_reason is not None:
                abort["transport_reason_type"] = type(transport_reason).__name__
                errno = getattr(transport_reason, "errno", None)
                if type(errno) is int:
                    abort["transport_errno"] = errno
        if getattr(error, "transport_attempts", None):
            abort["transport_attempts"] = error.transport_attempts
        with (self.directory / "abort.json").open("x") as file:
            json.dump(abort, file, indent=2)
            file.write("\n")
        return abort


def run_probes(plan: ProbePlan, backend: Backend, directory: Path, *, max_calls: int = 400,
               concurrency: int = 1, progress=None) -> dict:
    if type(concurrency) is not int or not 1 <= concurrency <= 16:
        raise ValueError("Concurrency must be an integer in [1,16]")
    cases = plan.cases()
    if len(cases) > max_calls:
        raise ValueError(f"Plan requires {len(cases)} calls, exceeding --max-calls={max_calls}")
    manifest = {"kind": "pose_probe_experiment", "created_at": datetime.now(timezone.utc).isoformat(),
                "engine_version": __version__, "python_version": platform.python_version(),
                "renderer_version": RENDERER_VERSION, "source_files": source_manifest(),
                "protocol": plan.manifest(), "backend": backend.metadata(),
                "execution": {"concurrency": concurrency, "submission_order": "manifest cases",
                              "journal_order": "completion order"},
                "cases": [case.record() for case in cases]}
    manifest["manifest_hash"] = digest(manifest)
    return execute_probes(manifest, cases, backend, directory, concurrency, progress)


def resume_probes(source: Path, backend: Backend, directory: Path, *, max_calls: int = 400,
                  concurrency: int = 1, progress=None) -> dict:
    """Explicit infrastructure recovery; never resample a received model answer."""
    if type(concurrency) is not int or not 1 <= concurrency <= 16:
        raise ValueError("Concurrency must be an integer in [1,16]")
    original, report = load_probe_report(source)
    if report["completed_trials"] == report["planned_trials"]:
        raise ValueError("Cannot resume a complete experiment")
    if original["backend"] != backend.metadata():
        raise ValueError("Resume requires identical backend, model and generation settings")
    current_sources = source_manifest()
    # Same rule as the multi-turn runner: every experimental source must be
    # byte-identical, so a recovery can never introduce a new condition.
    if original["source_files"] != current_sources:
        changed = sorted(name for name in set(original["source_files"]) | set(current_sources)
                         if original["source_files"].get(name) != current_sources.get(name))
        raise ValueError(f"Resume refused: experimental source changed ({', '.join(changed)})")
    if original["python_version"] != platform.python_version():
        raise ValueError("Resume requires the same Python version")
    path = source / "trials.jsonl"
    inherited = [json.loads(line) for line in path.read_text().splitlines() if line] if path.exists() else []
    completed = {row["case_id"] for row in inherited}
    case_type = ProbeCase
    if original["protocol"].get("case_type") == "ablation":
        from .ablation import AblationCase
        case_type = AblationCase
    elif original["protocol"].get("case_type") == "nd":
        from .ndprobes import NdCase
        case_type = NdCase
    cases = [case_type(**{field.name: case[field.name] for field in fields(case_type)})
             for case in original["cases"] if case["id"] not in completed]
    if len(cases) > max_calls:
        raise ValueError("Remaining calls exceed --max-calls")
    manifest = {key: value for key, value in original.items() if key != "manifest_hash"}
    manifest.update(created_at=datetime.now(timezone.utc).isoformat(), source_files=current_sources,
                    execution={"concurrency": concurrency, "submission_order": "remaining manifest cases",
                               "journal_order": "inherited rows then completion order"})
    manifest["recovery"] = {"parent_directory": str(source.resolve()),
                            "parent_manifest_hash": original["manifest_hash"],
                            "inherited_trials_hash": digest(inherited),
                            "inherited_trials": len(inherited), "remaining_calls": len(cases),
                            "parent_abort": report.get("abort"),
                            "rule": "Explicit resume of missing responses only; received answers never retried"}
    manifest["manifest_hash"] = digest(manifest)
    return execute_probes(manifest, cases, backend, directory, concurrency, progress, inherited)


def execute_probes(manifest, cases, backend, directory, concurrency, progress, inherited=()) -> dict:
    journal = Journal(directory, manifest)
    for row in inherited:
        journal.append(row)
    score = scorer_for(manifest["protocol"])
    abort = None
    try:
        for index, (case, completion) in enumerate(complete_cases(cases, backend, concurrency), 1):
            scores = score(completion.text if completion.status == "completed" else "", case.expected)
            journal.append({"case_id": case.id, "recorded_at": datetime.now(timezone.utc).isoformat(),
                            "request": {"system": getattr(case, "system_input", POSE_PROMPT), "user": case.user_input},
                            "completion": completion.record(), "scores": scores})
            if progress:
                progress(index + len(inherited), len(manifest["cases"]), case.id)
    except BaseException as error:
        abort = journal.record_abort(error)
        raise
    finally:
        # Infrastructure failures leave an explicitly incomplete, analyzable run.
        report = analyze_probes(manifest, journal.rows)
        if abort:
            report["abort"] = abort
        journal.write_report(report, report_markdown(report, manifest))
    return report


def complete_cases(cases, backend: Backend, concurrency: int):
    if concurrency == 1:
        for case in cases:
            yield case, backend.complete(getattr(case, "system_input", POSE_PROMPT), case.user_input,
                                         getattr(case, "response_schema", POSE_SCHEMA))
        return
    # Cancel queued work on failure, but journal already running successful calls.
    # No failed request is retried and the final report remains incomplete.
    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = {executor.submit(backend.complete, getattr(case, "system_input", POSE_PROMPT), case.user_input,
                                   getattr(case, "response_schema", POSE_SCHEMA)): case
                   for case in cases}
        failure = None
        for future in as_completed(futures):
            if future.cancelled():
                continue
            try:
                completion = future.result()
            except Exception as error:
                failure = failure or error
                for pending in futures:
                    pending.cancel()
            else:
                yield futures[future], completion
        if failure is not None:
            raise failure


def load_probe_report(directory: Path) -> tuple[dict, dict]:
    manifest = json.loads((directory / "manifest.json").read_text())
    claimed_hash = manifest["manifest_hash"]
    if digest({key: value for key, value in manifest.items() if key != "manifest_hash"}) != claimed_hash:
        raise ValueError("Manifest hash mismatch")
    path = directory / "trials.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line] if path.exists() else []
    report = analyze_probes(manifest, rows)
    if (directory / "abort.json").exists():
        report["abort"] = json.loads((directory / "abort.json").read_text())
    return manifest, report
