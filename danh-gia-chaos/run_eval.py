"""Evaluate K8s-Hub's root-cause analysis (RCA) with faults injected by Chaos Mesh.

Test system: Sock Shop (sock-shop/sock-shop.yaml) with a steady user load
(sock-shop/load-generator.yaml) on lab1. Chaos Mesh 2.8.9 (chaos-mesh/values.yaml) may only
inject into the namespace sock-shop.

For every case:
  1. wait until every Sock Shop deployment is available and the previous fault is out of
     the analysis window (GAP_MINUTES after it was cleared);
  2. create the case's Chaos Mesh experiment(s) - one fault, or two faults on two services
     at the same time;
  3. let the fault act for FAULT_MINUTES; the experiment's own duration is longer, so the
     fault is still active while the diagnosis reads the cluster state;
  4. start two diagnoses through the K8s-Hub API (POST /rca/runs):
       - "front-end": focused on the front-end workload, where users see the problem;
         deterministic part only (with_report=false);
       - "namespace": the whole namespace sock-shop, no target, with the AI report
         (LLM_PROVIDER/LLM_MODEL below), graded strictly as the ranker "k8s-hub+llm";
  5. delete the experiment(s) and wait for Sock Shop to recover.

The diagnosis is the system under test, exactly as deployed on lab1 (app APP below; the
meta line of every results file records the images actually running): this script never
changes K8s-Hub, it only calls its API like the web page does.

Grading follows RCAEval (Pham et al., 2025): a case is a hit at rank r when the r-th
ranked cause is an event on the faulty SERVICE (its Deployment, its pods or its Service).
AC@k = share of cases with a hit in the top k; Avg@k = mean of AC@1..AC@k; MRR = mean
of 1/r (0 when missed). K8s-Hub stores the top 3 causes, so k <= 3. The event type is
also checked against the fault family (fine-grained hit).

Two simple rankers are computed from the SAME detected events of each diagnosis, to show
what the causal graph and PageRank add: "prior" (type prior x prior_factor only, no graph)
and "earliest" (first anomaly in time).

Two lanes in parallel (10/12/2026): two identical copies of Sock Shop, in sock-shop and
sock-shop-b, each run by its own process (--namespace, --only). A lane injects only when the
other lane has no experiment and all of its deployments are available (--other-namespace), so
at most one fault acts on the node at any time and the node's overhead stays the same.

Usage (from this folder; the password only lives in this process's environment):
    K8SHUB_EMAIL=... K8SHUB_PASSWORD=... python -u run_eval.py --name 20261210-a \
        --namespace sock-shop --other-namespace sock-shop-b --only s01,s03 [--resume]
    python run_eval.py --name 20261210 --summary-only --merge 20261210-a,20261210-b
Needs ssh to lab1 (kubectl there), K8s-Hub at http://lab1:30800, Prometheus at :30090.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path

NS = "sock-shop"
API = "http://lab1:30800/api/backend"
PROMETHEUS = "http://lab1:30090"
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "lab1@lab1"]
CHAOS_API = "chaos-mesh.org/v1alpha1"
CHAOS_KINDS = "stresschaos,podchaos,networkchaos"
RESULTS = Path(__file__).parent / "results"

FAULT_MINUTES = 3  # fault active before the diagnosis starts (5 until Beyla was scraped every 10 s)
CHAOS_DURATION = "15m"  # safety net: Chaos Mesh recovers by itself if this script dies
# Window of each diagnosis (--lookback). The deployed API accepted >= 15 minutes until the RCA
# fixes of 10/12/2026 (app 33573ed) lowered the floor to 5. 6 = 3 minutes of baseline (BARO's
# normal period: 12 points at its 15 s step, above the authors' floor of 4; 18 points at the
# 10 s scrape for the detectors) + 3 minutes of fault. It was 10 (5 + 5) while Beyla was
# scraped every 60 s: 3 minutes then held only 3 latency points; at 10 s, 18.
LOOKBACK_MINUTES = 6
APP = "b6ca0aa"  # K8s-Hub version under test: three-layer RCA after the lab1 fixes of 10/12/2026 (built locally)
# cleared -> next injection, so that the next window starts after the last fault (+1 min margin:
# K8s-Hub's queries look back 1 minute since 8f06e2e; it was 2 with 5-minute throttling windows).
GAP_MINUTES = LOOKBACK_MINUTES - FAULT_MINUTES + 1
# A container throttled at least this share of its CPU periods is not at its baseline yet.
QUIET_THROTTLE = 0.25
RUN_TIMEOUT = 300
REPORT_TIMEOUT = 300
# The AI report's model: enough for checking three hypotheses with four tool calls, and cheap
# (OpenRouter, 0.09 / 0.36 USD per million tokens in / out on 10/12/2026).
LLM_PROVIDER = "openrouter"
LLM_MODEL = "openai/gpt-oss-120b"

SERVICES = ("carts", "catalogue", "orders")
FAULTS = ("cpu", "mem", "pod-failure", "delay", "loss")
MULTI = (
    (("cpu", "catalogue"), ("delay", "carts")),
    (("mem", "orders"), ("pod-failure", "catalogue")),
    (("loss", "carts"), ("cpu", "orders")),
)

# Event types that name each fault family (fine-grained grading).
FAMILY = {
    "cpu": {"CpuThrottling"},
    "mem": {"MemoryNearLimit", "MemoryLeak", "OOMKilled"},
    "pod-failure": {
        "PodNotReady", "ReplicasUnavailable", "ProbeFailed", "CrashLoop", "RestartSpike",
        "ServiceNoEndpoints", "ContainerConfigError",
    },
    "delay": {"LatencySpike"},
    "loss": {"ErrorRateSpike", "LatencySpike", "DownstreamErrors"},
}  # fmt: skip

# Type priors of K8s-Hub (backend/app/modules/rca/model.py, EVENT_TYPES; same in b9d406d and 33573ed),
# used only by the "prior" ranker.
PRIOR = {
    "Rollout": 1.0, "ConfigChange": 0.95, "ScaleChange": 0.9, "ApprovalExecuted": 1.0,
    "NodeCordon": 0.8, "GitOpsSync": 0.95, "HelmRelease": 0.95, "SecretChange": 0.9,
    "MemoryNearLimit": 0.9, "MemoryLeak": 0.85, "CpuThrottling": 0.7, "NodePressure": 0.9,
    "NodeSaturated": 0.85, "NodeNotReady": 0.9, "PvcPending": 0.9, "HpaAtMax": 0.5,
    "ImagePullError": 0.8, "ContainerConfigError": 0.8, "OOMKilled": 0.7, "ProbeFailed": 0.6,
    "VolumeMountFailed": 0.7, "Unschedulable": 0.6, "Evicted": 0.5, "LogErrorSpike": 0.5,
    "CrashLoop": 0.5, "RestartSpike": 0.3, "PodNotReady": 0.3, "ReplicasUnavailable": 0.2,
    "RolloutStuck": 0.4, "ServiceNoEndpoints": 0.4, "ErrorRateSpike": 0.3, "LatencySpike": 0.3,
    "DownstreamErrors": 0.6,
}  # fmt: skip


def now() -> datetime:
    return datetime.now(UTC)


def iso(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def log(msg: str) -> None:
    print(f"[{now():%H:%M:%S}] {msg}", flush=True)


# --- cases ----------------------------------------------------------------------------


def cases() -> list[dict]:
    single = [(f, s) for f in FAULTS for s in SERVICES]
    random.Random(2026).shuffle(single)  # mixed order, fixed for every run
    out = [{"id": f"s{i:02d}", "faults": [list(p)]} for i, p in enumerate(single, 1)]
    out += [{"id": f"m{i:02d}", "faults": [list(a), list(b)]} for i, (a, b) in enumerate(MULTI, 1)]
    return out


# --- lab1 -----------------------------------------------------------------------------


# lab1 keeps etcd on a spinning disk: under heavy I/O the API server restarts and calls fail for a
# few minutes ("connection refused", "etcdserver: request timed out"). Every kubectl call here is
# idempotent (get, apply, delete), so a transient failure is retried instead of killing the run.
TRANSIENT = (
    "connection refused", "etcdserver", "timed out", "timeout", "unable to connect",
    "unable to return a response", "tls handshake", "eof", "connection reset", "i/o timeout",
    "server is currently unable", "too many requests",
)  # fmt: skip


def kubectl(args: str, stdin: str | None = None, check: bool = True, tries: int = 15) -> str:
    for attempt in range(1, tries + 1):
        try:
            proc = subprocess.run(
                [*SSH, f"kubectl {args}"], input=stdin, capture_output=True, text=True, timeout=180
            )
        except subprocess.TimeoutExpired:
            err, code = "ssh/kubectl timed out after 180 s", -1
        else:
            if proc.returncode == 0:
                return proc.stdout
            err, code = proc.stderr.strip() or proc.stdout.strip(), proc.returncode
        if attempt < tries and any(t in err.lower() for t in TRANSIENT):
            log(f"kubectl {args.split()[0]} failed ({err[:90]}); retry {attempt}/{tries - 1}")
            time.sleep(20)
            continue
        if check:
            raise RuntimeError(f"kubectl {args}: {err}")
        return ""
    return ""


def ssh_text(command: str) -> str:
    try:
        proc = subprocess.run([*SSH, command], capture_output=True, text=True, timeout=60)
        return proc.stdout.strip()
    except subprocess.TimeoutExpired:
        return ""


def node_state() -> dict:
    """I/O pressure, load and API server restarts: the run's 'stable overhead' check."""
    out = ssh_text(
        "awk '/some/{print $2, $3}' /proc/pressure/io; cut -d' ' -f1 /proc/loadavg; "
        # /readyz prints "ok" without a newline: echo one, or the next number sticks to it.
        "timeout 20 kubectl get --raw /readyz 2>/dev/null || echo notready; echo; "
        "timeout 20 kubectl get pod -n kube-system -l component=kube-apiserver "
        "-o jsonpath='{.items[0].status.containerStatuses[0].restartCount}' 2>/dev/null"
    ).split()
    state = {"io_avg10": None, "io_avg60": None, "load1": None, "ready": False, "apiserver_restarts": None}
    try:
        state["io_avg10"] = float(out[0].split("=")[1])
        state["io_avg60"] = float(out[1].split("=")[1])
        state["load1"] = float(out[2])
        state["ready"] = out[3] == "ok"
        state["apiserver_restarts"] = int(out[4]) if len(out) > 4 and out[4].isdigit() else None
    except (IndexError, ValueError):
        pass
    return state


def wait_calm(max_io60: float = 35.0, limit_s: int = 3600) -> dict:
    """Wait until the API is ready and the I/O pressure is back to the baseline level."""
    start, state, shown = time.time(), node_state(), 0.0
    while time.time() - start < limit_s:
        if state["ready"] and state["io_avg60"] is not None and state["io_avg60"] < max_io60:
            return state
        if time.time() - shown > 300:
            log(f"waiting for a calm node: {state}")
            shown = time.time()
        time.sleep(30)
        state = node_state()
    log(f"node still busy after {limit_s // 60} min: {state}")
    return state


def prom_scalar(query: str) -> float:
    url = f"{PROMETHEUS}/api/v1/query?" + urllib.parse.urlencode({"query": query})
    data = json.load(urllib.request.urlopen(url, timeout=30))
    result = data["data"]["result"]
    return float(result[0]["value"][1]) if result else 0.0


def unavailable(ns: str | None = None) -> list[str]:
    items = json.loads(kubectl(f"get deploy -n {ns or NS} -o json"))["items"]
    return [
        d["metadata"]["name"]
        for d in items
        if (d.get("status", {}).get("availableReplicas") or 0) < (d["spec"].get("replicas") or 0)
    ]


def throttled_share(ns: str | None = None, over_minutes: int = 0) -> float:
    """The most throttled container of the namespace over the last minute, or the highest
    such value over the last `over_minutes` minutes."""
    sel = f'namespace="{ns or NS}", container!="", container!="POD"'
    query = (
        f"max(sum by (pod, container) (rate(container_cpu_cfs_throttled_periods_total{{{sel}}}[1m]))"
        f" / sum by (pod, container) (rate(container_cpu_cfs_periods_total{{{sel}}}[1m])))"
    )
    if over_minutes:
        query = f"max_over_time(({query})[{over_minutes}m:15s])"
    return prom_scalar(query)


def wait_quiet(limit_s: int = 1200) -> float:
    """Seconds waited until no container is throttled. Ready is not quiet: carts' JVM,
    restarted by a pod failure, warmed up throttled (300m limit) for ~20 minutes and
    leaked into the next two cases (s09, s10 of 20261210-eval)."""
    start = time.time()
    while time.time() - start < limit_s:
        try:
            if throttled_share() < QUIET_THROTTLE:
                break
        except (OSError, ValueError, KeyError):  # Prometheus unreachable: don't block the run
            break
        time.sleep(15)
    return time.time() - start


def wait_healthy(limit_s: int = 900) -> list[str]:
    deadline = time.time() + limit_s
    missing = unavailable()
    while missing and time.time() < deadline:
        time.sleep(15)
        missing = unavailable()
    return missing


def wait_other_lane(other: str | None, limit_s: int = 1800) -> float:
    """Seconds waited until the other lane has no experiment and is fully available."""
    if not other:
        return 0.0
    start = time.time()
    while time.time() - start < limit_s:
        active = json.loads(
            kubectl(f"get {CHAOS_KINDS} -n {other} -l rca-eval=chaos -o json", check=False) or "{}"
        ).get("items") or []
        if not active and not unavailable(other):
            break
        time.sleep(10)
    return time.time() - start


def memory_size_mb(service: str) -> int:
    """Memory to allocate so the container sits at ~97% of its limit (detector: >= 90%)."""
    sel = f'namespace="{NS}", container="{service}"'
    used = prom_scalar(f"max(container_memory_working_set_bytes{{{sel}}})")
    limit = prom_scalar(f'max(kube_pod_container_resource_limits{{{sel}, resource="memory"}})')
    return max(32, int((0.97 * limit - used) / 2**20))


def chaos_manifest(case_id: str, fault: str, service: str) -> dict:
    meta = {
        "name": f"{case_id}-{fault}-{service}",
        "namespace": NS,
        "labels": {"rca-eval": "chaos", "rca-eval-case": case_id},
    }
    selector = {"namespaces": [NS], "labelSelectors": {"name": service}}
    base = {"mode": "all", "selector": selector, "duration": CHAOS_DURATION}
    if fault == "cpu":
        spec = {**base, "containerNames": [service],
                "stressors": {"cpu": {"workers": 2, "load": 100}}}  # fmt: skip
        return {"apiVersion": CHAOS_API, "kind": "StressChaos", "metadata": meta, "spec": spec}
    if fault == "mem":
        size = memory_size_mb(service)
        spec = {**base, "containerNames": [service],
                "stressors": {"memory": {"workers": 1, "size": f"{size}MB"}}}  # fmt: skip
        return {"apiVersion": CHAOS_API, "kind": "StressChaos", "metadata": meta, "spec": spec}
    if fault == "pod-failure":
        spec = {**base, "action": "pod-failure"}
        return {"apiVersion": CHAOS_API, "kind": "PodChaos", "metadata": meta, "spec": spec}
    if fault == "delay":
        spec = {**base, "action": "delay", "direction": "to",
                "delay": {"latency": "300ms", "jitter": "50ms", "correlation": "0"}}  # fmt: skip
        return {"apiVersion": CHAOS_API, "kind": "NetworkChaos", "metadata": meta, "spec": spec}
    if fault == "loss":
        spec = {**base, "action": "loss", "direction": "to",
                "loss": {"loss": "50", "correlation": "0"}}  # fmt: skip
        return {"apiVersion": CHAOS_API, "kind": "NetworkChaos", "metadata": meta, "spec": spec}
    raise ValueError(fault)


def chaos_status(case_id: str) -> list[dict]:
    out = kubectl(f"get {CHAOS_KINDS} -n {NS} -l rca-eval-case={case_id} -o json")
    rows = []
    for item in json.loads(out)["items"]:
        conds = {c["type"]: c["status"] for c in item.get("status", {}).get("conditions") or []}
        records = item.get("status", {}).get("experiment", {}).get("containerRecords") or []
        rows.append({
            "name": item["metadata"]["name"],
            "kind": item["kind"],
            "conditions": conds,
            "targets": [r.get("id") for r in records],
            "phases": [r.get("phase") for r in records],
        })  # fmt: skip
    return rows


def clear_chaos() -> None:
    """Delete this lane's experiments and make sure none is left (never raises)."""
    for _ in range(10):
        kubectl(f"delete {CHAOS_KINDS} -n {NS} -l rca-eval=chaos --wait=true --timeout=180s",
                check=False)  # fmt: skip
        left = kubectl(f"get {CHAOS_KINDS} -n {NS} -l rca-eval=chaos -o name", check=False)
        if not left.strip():
            return
        time.sleep(20)
    log(f"experiments still present after cleanup: {left.split()}")


# --- K8s-Hub API ----------------------------------------------------------------------


class Api:
    def __init__(self) -> None:
        self.token: str | None = None
        self.refresh: str | None = None

    def _send(self, method: str, path: str, body: dict | None, auth: bool) -> dict:
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(API + path, data=data, method=method)
        req.add_header("Content-Type", "application/json")
        if auth:
            req.add_header("Authorization", f"Bearer {self.token}")
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
        return json.loads(raw) if raw else {}

    def login(self) -> None:
        pair = self._send("POST", "/auth/login", {
            "email": os.environ["K8SHUB_EMAIL"], "password": os.environ["K8SHUB_PASSWORD"],
        }, auth=False)  # fmt: skip
        self.token, self.refresh = pair["access_token"], pair["refresh_token"]

    def call(self, method: str, path: str, body: dict | None = None) -> dict:
        if self.token is None:
            self.login()
        try:
            return self._send(method, path, body, auth=True)
        except urllib.error.HTTPError as exc:
            if exc.code != 401:
                raise
            self.login()  # access tokens last 60 minutes
            return self._send(method, path, body, auth=True)

    def logout(self) -> None:
        if self.refresh:
            try:
                self._send("POST", "/auth/logout", {"refresh_token": self.refresh}, auth=True)
            except urllib.error.HTTPError:
                pass

    def diagnose(self, target: str | None) -> dict:
        # Layer 3, the AI check and report, on the namespace diagnosis only: one LLM run per
        # case. It may name another rank as the root cause, or refute one.
        report = target is None
        body = {"namespace": NS, "lookback_minutes": LOOKBACK_MINUTES, "with_report": report}
        if report:
            body.update(provider=LLM_PROVIDER, model=LLM_MODEL)
        if target:
            body.update(target_kind="Workload", target_name=target)
        run = self.call("POST", "/rca/runs", body)
        deadline = time.time() + RUN_TIMEOUT
        while run.get("status") in ("pending", "running") and time.time() < deadline:
            time.sleep(3)
            run = self.call("GET", f"/rca/runs/{run['id']}")
        # The report starts once the analysis is stored: "none" until then.
        deadline = time.time() + REPORT_TIMEOUT
        while (report and run.get("status") == "completed"
               and run.get("report_status") in ("none", "running") and time.time() < deadline):
            time.sleep(5)
            run = self.call("GET", f"/rca/runs/{run['id']}")
        return run


def _report(run: dict) -> dict:
    """What the AI decided: its root cause and a verdict per rank (the summary for reading)."""
    report = run.get("report") or {}
    return {
        "status": run.get("report_status"),
        "root_cause_rank": report.get("root_cause_rank"),
        "verdicts": {str(v.get("rank")): v.get("status") for v in report.get("verdicts") or []},
        "summary": (report.get("summary") or "")[:400],
    }


def compact_run(run: dict) -> dict:
    graph = run.get("graph") or {}
    events = [
        {
            "id": e["id"],
            "type": e["type"],
            "start": e.get("start"),
            "severity": e.get("severity"),
            "in_graph": e.get("in_graph"),
            "prior_factor": (e.get("attrs") or {}).get("prior_factor", 1.0),
            "summary": e.get("summary"),
        }
        for e in graph.get("events") or []
    ]
    created, finished = run.get("created_at"), run.get("finished_at")
    seconds = None
    if created and finished:
        seconds = (
            datetime.fromisoformat(finished.replace("Z", "+00:00"))
            - datetime.fromisoformat(created.replace("Z", "+00:00"))
        ).total_seconds()
    return {
        "id": run.get("id"),
        "status": run.get("status"),
        "error": run.get("error"),
        "window": [run.get("window_start"), run.get("window_end")],
        "seconds": seconds,
        "hypotheses": [
            {k: h.get(k) for k in ("rank", "event_id", "score", "chain", "rules")}
            for h in run.get("hypotheses") or []
        ],
        "warnings": run.get("warnings") or [],
        "report": _report(run),
        "scope": graph.get("namespaces"),
        "seeds": graph.get("seeds") or [],
        "n_edges": len(graph.get("edges") or []),
        "events": events,
        # Layer 1 on its own (K8s-Hub >= dd6356a): Multi-source BARO's service ranking.
        "baro": graph.get("baro"),
    }


# --- grading --------------------------------------------------------------------------


def service_of(event_id: str, ns: str = NS) -> str | None:
    """`CpuThrottling:Pod/sock-shop/carts-5ddd87bf6b-p8hh8` -> `carts`."""
    _, _, key = event_id.partition(":")
    parts = key.split("/", 2)
    if len(parts) != 3 or parts[1] != ns:
        return None
    kind, _, name = parts
    if kind == "Pod":
        bits = name.rsplit("-", 2)  # <deployment>-<replicaset hash>-<pod hash>
        return bits[0] if len(bits) == 3 else name
    return name


def first_hit(
    ranked: list[str], service: str, family: set[str], ns: str = NS
) -> tuple[int | None, bool]:
    for rank, event_id in enumerate(ranked, 1):
        if service_of(event_id, ns) == service:
            return rank, event_id.partition(":")[0] in family
    return None, False


def rankers(run: dict) -> dict[str, list[str]]:
    events = run["events"]
    by_prior = sorted(
        events,
        key=lambda e: (
            -PRIOR.get(e["type"], 0.0) * float(e["prior_factor"] or 1.0),
            e["start"] or "",
        ),
    )
    by_time = sorted(events, key=lambda e: e["start"] or "")
    out = {
        "k8s-hub": [h["event_id"] for h in sorted(run["hypotheses"], key=lambda h: h["rank"])],
        "prior": [e["id"] for e in by_prior],
        "earliest": [e["id"] for e in by_time],
    }
    rep = run.get("report") or {}
    if rep.get("status") == "done":
        # The AI's answer: its root cause first, then the others, refuted ones last. When it
        # names no root cause it gave no answer: an empty list, a miss.
        hyps = sorted(run["hypotheses"], key=lambda h: h["rank"])
        verdict = rep.get("verdicts") or {}
        root = rep.get("root_cause_rank")

        def key(h: dict) -> tuple:
            return (h["rank"] != root, verdict.get(str(h["rank"])) == "refuted", h["rank"])

        out["k8s-hub+llm"] = [h["event_id"] for h in sorted(hyps, key=key)] if root else []
    if "baro" in run:
        # BARO alone names services, not causes: graded on the service only (its
        # type_ok is meaningless — the pseudo type never matches a fault family).
        services = (run["baro"] or {}).get("services") or []
        out["baro"] = [f"Baro:Workload/{s['namespace']}/{s['name']}" for s in services]
    return out


def grade(row: dict) -> dict:
    out = {}
    for mode, run in row["runs"].items():
        for name, ranked in rankers(run).items():
            top = ranked[:3]
            hits = []
            for fault, service in row["faults"]:
                ns = row.get("namespace", "sock-shop")
                rank, type_ok = first_hit(top, service, FAMILY[fault], ns)
                hits.append({"fault": fault, "service": service, "rank": rank, "type_ok": type_ok})
            out[f"{mode}/{name}"] = hits
    return out


def metrics(ranks: list[int | None]) -> dict:
    n = len(ranks) or 1
    ac = {k: sum(1 for r in ranks if r is not None and r <= k) / n for k in (1, 2, 3)}
    return {
        "n": len(ranks),
        "AC@1": ac[1],
        "AC@3": ac[3],
        "Avg@3": (ac[1] + ac[2] + ac[3]) / 3,
        "MRR": sum(1 / r for r in ranks if r) / n,
    }


def summarize(rows: list[dict]) -> tuple[dict, str]:
    graded = [(row, grade(row)) for row in rows]
    keys = sorted({k for _, g in graded for k in g})
    single = [(row, g) for row, g in graded if len(row["faults"]) == 1]
    multi = [(row, g) for row, g in graded if len(row["faults"]) > 1]
    summary: dict = {"overall": {}, "by_fault": {}, "type_ok": {}, "multi": {}}
    for key in keys:
        ranks = [g[key][0]["rank"] for _, g in single]
        summary["overall"][key] = metrics(ranks)
        summary["type_ok"][key] = sum(1 for _, g in single if g[key][0]["type_ok"]) / (
            len(single) or 1
        )
        summary["by_fault"][key] = {
            f: metrics([g[key][0]["rank"] for row, g in single if row["faults"][0][0] == f])
            for f in FAULTS
        }
        # RCAEval's AC@k with several root causes: causes found in the top k / min(k, causes).
        def ac(k: int, hits: list[dict]) -> float:
            return sum(1 for h in hits if h["rank"] and h["rank"] <= k) / min(k, len(hits))

        summary["multi"][key] = {
            "cases": len(multi),
            "both_in_top3": sum(1 for _, g in multi if all(h["rank"] for h in g[key])),
            "one_in_top3": sum(1 for _, g in multi if any(h["rank"] for h in g[key])),
            "top1_is_a_cause": sum(1 for _, g in multi if any(h["rank"] == 1 for h in g[key])),
            "AC@1": sum(ac(1, g[key]) for _, g in multi) / (len(multi) or 1),
            "AC@3": sum(ac(3, g[key]) for _, g in multi) / (len(multi) or 1),
        }
    seconds = [r["seconds"] for row in rows for r in row["runs"].values() if r.get("seconds")]
    summary["mean_seconds"] = sum(seconds) / len(seconds) if seconds else None
    summary["cases"] = [
        {"id": row["id"], "faults": row["faults"], "grades": g,
         "injected": all(c["conditions"].get("AllInjected") == "True" for c in row["chaos"])}
        for row, g in graded
    ]  # fmt: skip
    return summary, markdown(summary, rows)


def markdown(summary: dict, rows: list[dict]) -> str:
    pct = lambda x: f"{100 * x:.0f}%"  # noqa: E731
    lines = [
        f"# RCA evaluation with Chaos Mesh - {now():%Y-%m-%d %H:%M} UTC",
        "",
        f"Sock Shop on lab1, namespaces {', '.join(sorted({r.get('namespace', NS) for r in rows}))}. "
        f"{len(rows)} cases "
        f"({sum(1 for r in rows if len(r['faults']) == 1)} single-fault, "
        f"{sum(1 for r in rows if len(r['faults']) > 1)} two-fault). "
        f"Fault {FAULT_MINUTES} min before the diagnosis, window {LOOKBACK_MINUTES} min, "
        f"K8s-Hub app {APP}, with_report=false.",
        "",
        "## Single-fault cases (service level, top 3)",
        "",
        "| Mode / ranker | n | AC@1 | AC@3 | Avg@3 | MRR | type ok |",
        "|---|---|---|---|---|---|---|",
    ]
    for key, m in summary["overall"].items():
        lines.append(
            f"| {key} | {m['n']} | {pct(m['AC@1'])} | {pct(m['AC@3'])} | {pct(m['Avg@3'])} | "
            f"{m['MRR']:.2f} | {pct(summary['type_ok'][key])} |"
        )
    lines += ["", "## By fault type (AC@1 / AC@3)", ""]
    lines.append("| Mode / ranker | " + " | ".join(FAULTS) + " |")
    lines.append("|---|" + "---|" * len(FAULTS))
    for key, per in summary["by_fault"].items():
        cells = [f"{pct(per[f]['AC@1'])} / {pct(per[f]['AC@3'])}" for f in FAULTS]
        lines.append(f"| {key} | " + " | ".join(cells) + " |")
    lines += ["", "## Two-fault cases", "", "| Mode / ranker | cases | AC@1 | AC@3 | "
              "both in top 3 | at least one | top 1 is a cause |",
              "|---|---|---|---|---|---|---|"]  # fmt: skip
    for key, m in summary["multi"].items():
        lines.append(
            f"| {key} | {m['cases']} | {pct(m['AC@1'])} | {pct(m['AC@3'])} | "
            f"{m['both_in_top3']} | {m['one_in_top3']} | {m['top1_is_a_cause']} |"
        )
    lines += ["", f"Mean diagnosis time: {summary['mean_seconds']:.1f} s"
              if summary["mean_seconds"] else "", "", "## Cases", "",
              "| Case | Faults | Injected | namespace: top 3 | front-end: top 3 |",
              "|---|---|---|---|---|"]  # fmt: skip
    for row, case in zip(rows, summary["cases"]):
        tops = {m: ", ".join(h["event_id"] for h in r["hypotheses"]) or "-"
                for m, r in row["runs"].items()}  # fmt: skip
        faults = " + ".join(f"{f} on {s}" for f, s in row["faults"])
        lines.append(
            f"| {row['id']} | {faults} | {case['injected']} | {tops.get('namespace', '-')} | "
            f"{tops.get('front-end', '-')} |"
        )
    return "\n".join(lines) + "\n"


# --- main -----------------------------------------------------------------------------


def write_meta(api: Api, path: Path, todo: list[dict]) -> None:
    """What was tested, with what: kept next to the results (appended per start)."""
    images = kubectl(
        "get deploy -n k8s-hub -o jsonpath='{range .items[*]}{.metadata.name}={.spec.template"
        ".spec.containers[0].image}{\"\\n\"}{end}'",
        check=False,
    ).split()
    chaos = kubectl(
        "get deploy chaos-controller-manager -n chaos-mesh "
        "-o jsonpath='{.spec.template.spec.containers[0].image}'",
        check=False,
    )
    try:
        weights = api.call("GET", "/rca/weights")
    except Exception as exc:  # engineer+ only; the run does not depend on it
        weights = f"unavailable: {exc}"
    meta = {
        "started_at": iso(now()),
        "k8s_hub_images": images,
        "chaos_mesh_image": chaos,
        "learned_weights": weights,
        "parameters": {
            "FAULT_MINUTES": FAULT_MINUTES, "CHAOS_DURATION": CHAOS_DURATION,
            "GAP_MINUTES": GAP_MINUTES, "LOOKBACK_MINUTES": LOOKBACK_MINUTES,
            "SERVICES": SERVICES, "FAULTS": FAULTS,
        },
        "cases": todo,
    }  # fmt: skip
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    path.write_bytes(json.dumps([*old, meta], indent=2, ensure_ascii=False).encode("utf-8"))


def run_case(api: Api, case: dict) -> dict:
    row = {"id": case["id"], "namespace": NS, "faults": case["faults"], "chaos": [], "runs": {}}
    manifests = [chaos_manifest(case["id"], f, s) for f, s in case["faults"]]
    row["manifests"] = manifests
    row["injected_at"] = iso(now())
    kubectl("apply -f -", stdin=json.dumps({"apiVersion": "v1", "kind": "List", "items": manifests}))
    log(f"{case['id']}: injected " + ", ".join(m["metadata"]["name"] for m in manifests))
    time.sleep(45)
    row["chaos"] = chaos_status(case["id"])
    time.sleep(FAULT_MINUTES * 60 - 45)
    row["diagnosed_at"] = iso(now())
    # front-end first: the namespace run waits for the AI report, and the front-end window
    # must not slide a minute further into the fault while it does.
    for mode, target in (("front-end", "front-end"), ("namespace", None)):
        run = api.diagnose(target)
        row["runs"][mode] = compact_run(run)
        tops = [h["event_id"] for h in row["runs"][mode]["hypotheses"]]
        log(f"{case['id']}: {mode} -> {row['runs'][mode]['status']} {tops}")
    row["chaos_end"] = chaos_status(case["id"])
    row["node_after"] = node_state()
    clear_chaos()
    row["cleared_at"] = iso(now())
    return row


def invalid_reason(row: dict) -> str | None:
    """A case only counts if the cluster stayed healthy through its window."""
    before = (row.get("node_before") or {}).get("apiserver_restarts")
    after = (row.get("node_after") or {}).get("apiserver_restarts")
    if before is not None and after is not None and after != before:
        return f"kube-apiserver restarted during the window ({before} -> {after})"
    for mode, run in row["runs"].items():
        if run.get("status") != "completed":
            return f"{mode} diagnosis {run.get('status')}: {run.get('error')}"
    # Checked on the status read at diagnosis time: 45 s after the apply, Chaos Mesh may still
    # be selecting the pods.
    status = row.get("chaos_end") or row.get("chaos") or []
    if not status or not all(c["conditions"].get("AllInjected") == "True" for c in status):
        return "fault not injected"
    return None


def main() -> None:
    global NS, LOOKBACK_MINUTES, GAP_MINUTES, APP
    parser = argparse.ArgumentParser()
    parser.add_argument("--lookback", type=int, default=LOOKBACK_MINUTES,
                        help="window of each diagnosis, minutes")  # fmt: skip
    parser.add_argument("--name", required=True, help="results/<name>.jsonl")
    parser.add_argument("--only", help="comma-separated case ids")
    parser.add_argument("--resume", action="store_true", help="skip cases already in the file")
    parser.add_argument("--summary-only", action="store_true")
    parser.add_argument("--first-gap", type=float, default=0.0, help="minutes to wait first")
    parser.add_argument("--namespace", default=NS, help="this lane's copy of Sock Shop")
    parser.add_argument("--other-namespace", help="the other lane: never inject at the same time")
    parser.add_argument("--merge", help="summary over these result names (comma-separated)")
    args = parser.parse_args()

    NS = args.namespace
    LOOKBACK_MINUTES = args.lookback
    GAP_MINUTES = LOOKBACK_MINUTES - FAULT_MINUTES + 2
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f"{args.name}.jsonl"
    done = {}
    for name in (args.merge.split(",") if args.merge else [args.name]):
        meta_file = RESULTS / f"{name}-meta.json"
        if meta_file.exists() and args.summary_only:  # name the version these results were taken on
            images = json.loads(meta_file.read_text(encoding="utf-8"))[-1]["k8s_hub_images"]
            APP = next((i.rsplit(":", 1)[1] for i in images if "backend" in i), APP)
        source = RESULTS / f"{name}.jsonl"
        if source.exists():
            for line in source.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    done[row["id"]] = row

    if not args.summary_only:
        todo = cases()
        if args.only:
            wanted = set(args.only.split(","))
            todo = [c for c in todo if c["id"] in wanted]
        if args.resume:
            todo = [c for c in todo if c["id"] not in done]
        api = Api()
        api.login()
        log(f"{len(todo)} cases to run; logged in to K8s-Hub")
        write_meta(api, RESULTS / f"{args.name}-meta.json", todo)
        next_at = now() + timedelta(minutes=args.first_gap)
        attempts: dict[str, int] = {}
        postponed: dict[str, int] = {}
        queue = list(todo)
        try:
            while queue:
                case = queue.pop(0)
                attempts[case["id"]] = attempts.get(case["id"], 0) + 1
                clear_chaos()
                missing = wait_healthy()
                if missing:
                    log(f"{case['id']}: still unavailable after 15 min: {missing}")
                quiet = wait_quiet()
                if quiet > 30:
                    log(f"{case['id']}: waited {quiet / 60:.1f} min for throttling to settle")
                # The window holds LOOKBACK - FAULT minutes before the injection: they must come
                # after the recovery (pods restarted by a pod failure become ready minutes later).
                next_at = max(
                    next_at, now() + timedelta(minutes=LOOKBACK_MINUTES - FAULT_MINUTES)
                )
                wait = (next_at - now()).total_seconds()
                if wait > 0:
                    log(f"{case['id']}: waiting {wait / 60:.1f} min for a clean window")
                    time.sleep(wait)
                waited = wait_other_lane(args.other_namespace)
                if waited > 1:
                    log(f"{case['id']}: waited {waited / 60:.1f} min for the other lane")
                # The quiet check above runs right after the previous fault is cleared: a pod
                # restarted by a pod failure warms up (JVM, throttled) only after it, inside
                # this case's window (s09 of 20261210-final3). Check the part of the window
                # before the injection again, now; postpone at most 6 times (a JVM warms up
                # for ~20 minutes: s02 of 20261210-final4 ran on its tail after 3).
                try:
                    noisy = throttled_share(over_minutes=LOOKBACK_MINUTES - FAULT_MINUTES)
                    noisy_pods = unavailable()
                except (OSError, ValueError, KeyError):
                    noisy, noisy_pods = 0.0, []
                if (noisy >= QUIET_THROTTLE or noisy_pods) and postponed.get(case["id"], 0) < 6:
                    postponed[case["id"]] = postponed.get(case["id"], 0) + 1
                    log(f"{case['id']}: window not quiet (throttled {noisy:.2f},"
                        f" unavailable {noisy_pods}); postponed")  # fmt: skip
                    queue.insert(0, case)
                    attempts[case["id"]] -= 1
                    continue
                calm_start = time.time()
                before = wait_calm()
                if time.time() - calm_start > 60:
                    # The node was busy: its effects may still be in the coming window.
                    log(f"{case['id']}: node busy for {(time.time() - calm_start) / 60:.1f} min")
                    next_at = now() + timedelta(minutes=LOOKBACK_MINUTES)
                    queue.insert(0, case)
                    attempts[case["id"]] -= 1
                    continue
                try:
                    row = run_case(api, case | {"node_before": before})
                    row["node_before"] = before
                except Exception as exc:  # one broken case must not stop the others
                    clear_chaos()
                    log(f"{case['id']}: ERROR {type(exc).__name__}: {exc}")
                    row = {"id": case["id"], "namespace": NS, "faults": case["faults"],
                           "error": f"{type(exc).__name__}: {exc}", "runs": {}, "chaos": []}  # fmt: skip
                reason = row.get("error") or invalid_reason(row)
                row["unavailable_before"] = missing
                row["waited_other_lane_s"] = round(waited)
                row["attempt"] = attempts[case["id"]]
                if reason:
                    row["invalid"] = reason
                    log(f"{case['id']}: INVALID ({reason}); attempt {attempts[case['id']]}")
                    with (RESULTS / f"{args.name}-invalid.jsonl").open(
                        "a", encoding="utf-8", newline="\n"
                    ) as fh:
                        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    if attempts[case["id"]] < 3:
                        queue.append(case)  # run it again later, on a calm node
                else:
                    with path.open("a", encoding="utf-8", newline="\n") as fh:
                        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    done[row["id"]] = row
                cleared = row.get("cleared_at")
                next_at = (
                    datetime.fromisoformat(cleared.replace("Z", "+00:00")) if cleared else now()
                ) + timedelta(minutes=GAP_MINUTES)
        finally:
            clear_chaos()
            api.logout()

    order = [c["id"] for c in cases()]
    rows = sorted(done.values(), key=lambda r: order.index(r["id"]) if r["id"] in order else 99)
    summary, md = summarize(rows)
    (RESULTS / f"{args.name}-summary.json").write_bytes(
        json.dumps(summary, indent=2, ensure_ascii=False).encode("utf-8")
    )
    (RESULTS / f"{args.name}.md").write_bytes(md.encode("utf-8"))
    print(md)


if __name__ == "__main__":
    sys.exit(main())
