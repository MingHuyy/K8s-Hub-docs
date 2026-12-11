"""Run AIOpsLab fault-localization problems on lab1 with K8s-Hub as the agent.

Runs inside the aiopslab-runner container (Dockerfile in this folder), with AIOpsLab mounted at
/aiopslab and this folder at /work:

    python -u /work/run_aiopslab.py <problem id> [<problem id> ...]

K8SHUB_EMAIL and K8SHUB_PASSWORD are read from the environment only.

AIOpsLab's code is used unchanged: its problem registry, fault injectors, orchestrator and
evaluator decide the fault and grade the answer. Setup steps that lab1 already has, or cannot
take, are replaced at run time below (README.md lists them):
  1. OpenEBS is not installed: lab1's default StorageClass (local-path) serves the PVCs.
  2. AIOpsLab's own Prometheus is not installed: its node-exporter would clash with lab1's on
     port 9100, and AIOpsLab's grading never reads it.
  3. Chaos Mesh 2.6.2 is not installed: lab1 runs Chaos Mesh 2.8.9 with the same CRDs, and only
     injects into namespaces annotated chaos-mesh.org/inject=enabled, so the application
     namespace gets that annotation.
  4. Docker is optional: VirtualizationFaultInjector opens a Docker client that its Kubernetes
     faults never use.
  5. Once the application is ready, AIOpsLab's own wrk2 client runs its own workload script at
     its own rate (10 requests/s) without stopping, for a 4-minute warm-up and through the
     fault, so the window K8s-Hub reads has traffic before and after the fault. AIOpsLab's
     short workload still starts after the fault, as written.
  6. HotelReservation's pods request 50m CPU instead of 100m (limits unchanged): with 19 pods at
     100m the single node had 96 % of its CPU requested, and the rollout of the faulty image in
     the first trial could not be scheduled, so the fault never ran.
  7. Readiness waits are lengthened from 300 s to 900 s: lab1's disk is slow.
  8. SocialNetwork's two init containers clone DeathStarBench with --depth 1 and only the
     folders they copy (socialnetwork-lab1.yaml): lab1 reaches GitHub at about 100 KB/s and
     the full clone outlived the readiness wait. Same repository and branch as the chart.

The agent makes one diagnosis through the K8s-Hub API and submits the service of the
top-ranked root cause (the deterministic ranking). The service named by the AI report's root
cause is graded afterwards with AIOpsLab's own matching functions, for the second row.
"""
import asyncio
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "/aiopslab")

import aiopslab.orchestrator.orchestrator as orch_mod  # noqa: E402
from aiopslab.generators.fault import inject_symp  # noqa: E402
from aiopslab.generators.fault.base import FaultInjector  # noqa: E402
from aiopslab.generators.workload.wrk import Wrk  # noqa: E402
from aiopslab.orchestrator.evaluators.quantitative import is_exact_match, is_subset  # noqa: E402
from aiopslab.paths import TARGET_MICROSERVICES  # noqa: E402
from aiopslab.service import dock  # noqa: E402
from aiopslab.service.apps.hotelres import HotelReservation  # noqa: E402
from aiopslab.service.apps.socialnet import SocialNetwork  # noqa: E402
from aiopslab.service.kubectl import KubeCtl  # noqa: E402

API = os.environ.get("K8SHUB_API", "http://192.168.1.28:30800/api/backend")
LOOKBACK_MINUTES = 6     # 4-minute warm-up + the first 2 minutes of the fault
WAIT_AFTER_FAULT_S = 120  # Chaos Mesh faults of AIOpsLab last 200 s
WARMUP_S = 240
LLM = {"provider": "openrouter", "model": "openai/gpt-oss-120b"}
RESULTS = Path("/work/results")
LOAD_JOB = "aiopslab-bg-load"
SCRIPTS = {  # each application's workload script, as its problems use it
    "test-hotel-reservation": "hotelReservation/wrk2/scripts/hotel-reservation/mixed-workload_type_1.lua",
    "test-social-network": "socialNetwork/wrk2/scripts/social-network/compose-post.lua",
}


def log(msg: str) -> None:
    print(f"[{datetime.now(timezone.utc):%H:%M:%S}] {msg}", flush=True)


# --- setup replaced for lab1 -------------------------------------------------------------


class _NoPrometheus:
    def deploy(self):
        log("lab1: AIOpsLab's Prometheus not installed (lab1 has its own)")

    def teardown(self):
        pass


orch_mod.Prometheus = _NoPrometheus

_exec, _wait_ready, _wait_gone = KubeCtl.exec_command, KubeCtl.wait_for_ready, KubeCtl.wait_for_namespace_deletion


def _exec_command(self, command, input_data=None):
    if "openebs" in command:
        log(f"lab1: skipped `{command[:70]}` (local-path is the default StorageClass)")
        return ""
    return _exec(self, command, input_data)


def _wait_for_ready(self, namespace, sleep=2, max_wait=300):
    if namespace == "openebs":
        return None
    return _wait_ready(self, namespace, sleep, max(max_wait, 900))


def _wait_for_namespace_deletion(self, namespace, *args, **kwargs):
    if namespace == "openebs":
        return None
    return _wait_gone(self, namespace, *args, **kwargs)


_apply = KubeCtl.apply_configs


def _apply_configs(self, namespace, config_path):
    """HotelReservation's manifests with each pod's CPU request halved (setup change 6)."""
    path = Path(config_path)
    if path.name == "kubernetes" and path.parent.name == "hotelReservation":
        copy = Path("/tmp/hotelReservation-lab1")
        for src in path.rglob("*.yaml"):
            dst = copy / src.relative_to(path)
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(src.read_text().replace("cpu: 100m", "cpu: 50m"))
        log("lab1: HotelReservation CPU requests 100m -> 50m")
        config_path = str(copy)
    return _apply(self, namespace, config_path)


KubeCtl.exec_command = _exec_command
KubeCtl.apply_configs = _apply_configs
KubeCtl.wait_for_ready = _wait_for_ready
KubeCtl.wait_for_namespace_deletion = _wait_for_namespace_deletion


def _symptom_init(self, namespace):
    FaultInjector.__init__(self, namespace)
    self.namespace = namespace
    self.kubectl = KubeCtl()
    log("lab1: using the installed Chaos Mesh 2.8.9 (no Helm install of 2.6.2)")


inject_symp.SymptomFaultInjector.__init__ = _symptom_init

_docker_init = dock.Docker.__init__


def _optional_docker(self):
    try:
        _docker_init(self)
    except Exception:  # no Docker daemon in the runner; Kubernetes faults do not need it
        self.client = None


dock.Docker.__init__ = _optional_docker


def _prepare(app) -> None:
    """After the application is ready: let Chaos Mesh in, start the steady load, warm up."""
    kubectl = KubeCtl()
    kubectl.exec_command(f"kubectl annotate ns {app.namespace} chaos-mesh.org/inject=enabled --overwrite")
    url = f"http://{kubectl.get_cluster_ip(app.frontend_service, app.namespace)}:{app.frontend_port}"
    script = TARGET_MICROSERVICES / SCRIPTS[app.namespace]
    wrk = Wrk(rate=10, dist="exp", connections=2, duration=1800, threads=2)
    wrk.create_configmap(name="wrk2-payload-script", namespace="default", payload_script_path=script)
    wrk.create_wrk_job(job_name=LOAD_JOB, namespace="default", payload_script=script.name, url=url)
    log(f"lab1: steady load on {url}, warm-up {WARMUP_S} s")
    time.sleep(WARMUP_S)


def _with_prepare(deploy):
    def wrapped(self):
        deploy(self)
        _prepare(self)
    return wrapped


def _shallow_clone(deploy):
    """SocialNetwork's init containers clone DeathStarBench shallowly (setup change 8)."""
    def wrapped(self):
        extra = self.helm_configs.setdefault("extra_args", [])
        if "-f /work/socialnetwork-lab1.yaml" not in extra:
            extra.append("-f /work/socialnetwork-lab1.yaml")
            log("lab1: SocialNetwork init containers clone DeathStarBench shallowly")
        deploy(self)
    return wrapped


HotelReservation.deploy = _with_prepare(HotelReservation.deploy)
SocialNetwork.deploy = _with_prepare(_shallow_clone(SocialNetwork.deploy))


def stop_load() -> None:
    KubeCtl().exec_command(f"kubectl delete job {LOAD_JOB} -n default --ignore-not-found --wait=false")


# --- K8s-Hub -----------------------------------------------------------------------------


class Api:
    def __init__(self) -> None:
        self.token = None

    def _send(self, method: str, path: str, body: dict | None, auth: bool) -> dict:
        req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None,
                                     method=method, headers={"Content-Type": "application/json"})
        if auth:
            req.add_header("Authorization", f"Bearer {self.token}")
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
        return json.loads(raw) if raw else {}

    def call(self, method: str, path: str, body: dict | None = None) -> dict:
        if self.token is None:
            self.token = self._send("POST", "/auth/login", {"email": os.environ["K8SHUB_EMAIL"],
                                                           "password": os.environ["K8SHUB_PASSWORD"]},
                                    auth=False)["access_token"]
        return self._send(method, path, body, auth=True)


def service_of(event_id: str, namespace: str) -> str | None:
    """`CrashLoop:Pod/test-hotel-reservation/geo-5d9c8f7b6-x2k4q` -> `geo`."""
    parts = event_id.partition(":")[2].split("/", 2)
    if len(parts) != 3 or parts[1] != namespace:
        return None
    kind, _, name = parts
    if kind == "Pod":
        bits = name.rsplit("-", 2)  # <deployment>-<replicaset hash>-<pod hash>
        return bits[0] if len(bits) == 3 else name
    return name


class K8sHubAgent:
    """An AIOpsLab agent backed by K8s-Hub: one diagnosis, then one submission."""

    def __init__(self, namespace: str) -> None:
        self.namespace = namespace
        self.answer: list[str] | None = None
        self.record: dict = {}

    async def get_action(self, state: str) -> str:
        if self.answer is None:
            await asyncio.sleep(WAIT_AFTER_FAULT_S)
            self.answer = await asyncio.to_thread(self._diagnose)
        return "```\nsubmit(" + json.dumps(self.answer) + ")\n```"

    def _diagnose(self) -> list[str]:
        api, rec = Api(), self.record
        t0 = time.time()
        try:
            run = api.call("POST", "/rca/runs", {"namespace": self.namespace, "lookback_minutes": LOOKBACK_MINUTES,
                                                "with_report": True, **LLM})
            while run.get("status") in ("pending", "running") and time.time() - t0 < 300:
                time.sleep(3)
                run = api.call("GET", f"/rca/runs/{run['id']}")
            rec["algorithm_seconds"] = round(time.time() - t0, 1)
            while (run.get("status") == "completed" and run.get("report_status") in ("none", "running")
                   and time.time() - t0 < 600):
                time.sleep(5)
                run = api.call("GET", f"/rca/runs/{run['id']}")
            rec["report_seconds"] = round(time.time() - t0, 1)
        except (urllib.error.URLError, KeyError, TimeoutError) as exc:
            rec["error"] = repr(exc)
            log(f"K8s-Hub call failed: {exc!r}")
            return []
        hyps = sorted(run.get("hypotheses") or [], key=lambda h: h["rank"])
        report = run.get("report") or {}
        rec.update({
            "run_id": run.get("id"), "status": run.get("status"), "run_error": run.get("error"),
            "window": [run.get("window_start"), run.get("window_end")],
            "hypotheses": [{"rank": h["rank"], "event_id": h["event_id"], "score": h.get("score"),
                            "service": service_of(h["event_id"], self.namespace)} for h in hyps],
            "report_status": run.get("report_status"),
            "root_cause_rank": report.get("root_cause_rank"),
            "verdicts": {str(v.get("rank")): v.get("status") for v in report.get("verdicts") or []},
            "summary": (report.get("summary") or "")[:600],
            "tokens": report.get("tokens"),
        })
        in_app = [h for h in rec["hypotheses"] if h["service"]]
        rec["answer"] = [in_app[0]["service"]] if in_app else []
        root = next((h for h in rec["hypotheses"] if h["rank"] == rec["root_cause_rank"]), None)
        rec["answer_llm"] = [root["service"]] if root and root["service"] else []
        log(f"K8s-Hub {rec['run_id']}: ranks {[h['event_id'] for h in hyps]}, root {rec['root_cause_rank']}")
        return rec["answer"]


def grade_like_aiopslab(pred: list[str], target: str) -> dict:
    """AIOpsLab's localization score (exact match 100 %, else 100/len if the target is among the
    answers), with its own matching functions; used for the AI report's answer."""
    exact = is_exact_match(pred, target)
    sub = bool(pred) and is_subset([target], pred)
    accuracy = 100.0 if exact else (100.0 / len(pred) if sub else 0.0)
    return {"Localization Accuracy": accuracy, "success": exact or (sub and len(pred) == 1)}


# --- one problem -------------------------------------------------------------------------


async def run_problem(pid: str) -> dict:
    orch = orch_mod.Orchestrator(results_dir=RESULTS / "aiopslab")
    agent = K8sHubAgent(namespace="")
    orch.register_agent(agent, name="k8s-hub")
    started = datetime.now(timezone.utc).isoformat()
    try:
        orch.init_problem(pid)
        prob = orch.session.problem
        agent.namespace = prob.namespace
        injected = datetime.now(timezone.utc).isoformat()
        log(f"{pid}: fault injected on {prob.faulty_service}")
        out = await orch.start_problem(max_steps=3)
    finally:
        stop_load()
    results = {k: v for k, v in (out.get("results") or {}).items()}
    target = prob.faulty_service
    row = {
        "problem": pid, "session": orch.session.session_id, "target": target, "namespace": prob.namespace,
        "started": started, "injected": injected, "finished": datetime.now(timezone.utc).isoformat(),
        "aiopslab_results": results, "framework_overhead_s": out.get("framework_overhead"),
        "k8s_hub": agent.record,
        "llm_graded": grade_like_aiopslab(agent.record.get("answer_llm") or [], target),
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / f"{pid}.json").write_text(json.dumps(row, indent=2, ensure_ascii=False, default=str))
    log(f"{pid}: submitted {agent.answer}, AIOpsLab {results.get('Localization Accuracy')} "
        f"success={results.get('success')}; AI report {agent.record.get('answer_llm')}")
    return row


async def main(pids: list[str]) -> None:
    for pid in pids:
        await run_problem(pid)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
