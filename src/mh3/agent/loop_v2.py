"""Agent loop v2 for B2 and B3: one free main agent per track. v1 (loop.py) is the fixed pipeline.

The main ReAct agent decides its own order: read the literature, plan, read again, run an experiment,
inspect where it fails, plan again, ... until the run budget is spent or it calls finish.
Code enforces only the hard limits (requirements R4, R8, R9 and the team decisions):
  - at most TRIES training runs (a crash or a timeout counts),
  - at most 4 literature calls between two runs (Nick's session),
  - only settings from the menu, never the test split,
  - the same critic check before every run in both tracks (a "revise" costs no run, once per run).
Code gives the keep decision, the verdict on the prediction and the logbook row; the LLM only decides.
Resumes from the logbook, so a crash never repeats or loses a run. Same constructor as v1.
"""

import json
import os
import threading
import time

from mh3._deps import append_row, read_rows
from mh3.agent.card import Critique, HypothesisCard, card_config, verdict
from mh3.agent.loop import (B0_SUMMARY, BRIEFING, REPO, SKILLS, TRIES, _read, b0_mean, best_kept, error_pattern,
                            noise_band)
from mh3.agent.models import Router, UsageMeter, make_model
from mh3.agent.skills_wiring import check_skills, load_manifest
from mh3.config import B0_CONFIG, keep_change

MAIN_CALLS = 80  # cost guard for one track (about 20 model turns per run), not a research limit
SUB_CALLS = {"researcher": 10, "critic": 3}


class AgentLoopV2:
    """run_track() runs one track to its end. Everything external is injectable for tests."""

    def __init__(self, track, lit=None, runner=None, model_factory=make_model, tries=TRIES,
                 b2_model=None, results_dir=None, summary_path=B0_SUMMARY, skills_dir=SKILLS, log=print,
                 tracer=None, role_models=None, cooldown_s=0, max_gpu_c=None):
        assert track in ("B2", "B3"), "the agent runs the agent tracks B2 and B3"
        if runner is None:
            from mh3.runner import run_experiment as runner
        self.track, self.lit, self.runner, self.tries = track, lit, runner, tries
        self.model_factory, self.results_dir, self.log = model_factory, results_dir, log
        self.router = Router(track, role_models=role_models, **({"b2_model": b2_model} if b2_model else {}))
        self.tracer = tracer
        self.emit = tracer.emit if tracer else (lambda *a, **k: None)
        self.meter = UsageMeter()
        self.noise, self.b0 = noise_band(summary_path), b0_mean(summary_path)
        self.summary_path = summary_path
        self.system = _read(BRIEFING)
        self.skills_dir = skills_dir
        self.manifest = load_manifest(skills_dir)  # which skill goes to which role (skills/manifest.json)
        if problems := check_skills(self.manifest, skills_dir):
            raise RuntimeError("skill wiring is broken, fix skills/manifest.json:\n- " + "\n- ".join(problems))
        self.skills_used, self.skills_missing = set(), set()  # missing: in the manifest but not loaded
        self.cooldown_s, self._last_run_end = cooldown_s, 0.0  # pause between runs, so the GPU/CPU cools down
        self.max_gpu_c = max_gpu_c  # None: no heat guard (tests); scripts set it, default 68 C

    def _skills(self, role):
        texts = []
        for name in self.manifest["always"][role]:
            path = os.path.join(self.skills_dir, f"{name}.md")
            if os.path.exists(path):
                texts.append(_read(path))
                self.skills_used.add(name)
                self.emit("skill", role=role, skill=name, chars=len(texts[-1]))
            else:
                self.skills_missing.add(name)
                self.emit("skill_missing", role=role, skill=name)
        return texts

    def _agent(self, role, tools, user_text, calls):
        from langchain.agents import create_agent
        from langchain.agents.middleware import ModelCallLimitMiddleware, ModelRetryMiddleware

        name = self.router.pick(role)
        self.emit("agent_start", role=role, model=name, why=self.router.log[-1]["why"], tools=[t.name for t in tools])
        agent = create_agent(self.model_factory(name, role, self.meter), tools,
                             system_prompt="\n\n".join([self.system, *self._skills(role)]),
                             middleware=[ModelCallLimitMiddleware(run_limit=calls, exit_behavior="end"),
                                         ModelRetryMiddleware(max_retries=2)])
        self.emit("prompt", role=role, text=user_text)
        cfg = {"recursion_limit": 4 * calls + 10}
        if self.tracer:
            cfg.update(callbacks=[self.tracer], metadata={"mh3_role": role})
        result = agent.invoke({"messages": [{"role": "user", "content": user_text}]}, cfg)
        msgs = result.get("messages", [])
        text = msgs[-1].text if msgs and hasattr(msgs[-1], "text") else ""
        self.emit("agent_end", role=role, text=text)
        return text

    # ------------------------------------------------------------------ state

    def _ref(self):
        best = best_kept(self.rows)
        return (dict(best["config"]) if best else dict(B0_CONFIG)), (best["val"] if best else self.b0), best

    def _state(self):
        cfg, ref, best = self._ref()
        short = {k: round(ref[k], 4) for k in ("iou_martensite", "frac_mae_pp", "recall_martensite",
                                               "boundary_err_rate", "small_regions_missed") if k in ref}
        runs = [{"run": r["try"], "change": r.get("change"), "hypothesis": (r.get("card") or {}).get("hypothesis"),
                 "status": r.get("status"), "iou_martensite": (r.get("val") or {}).get("iou_martensite"),
                 "frac_mae_pp": (r.get("val") or {}).get("frac_mae_pp"), "decision": r.get("decision"),
                 "verdict": (r.get("verdict") or {}).get("verdict")} for r in self.rows]
        lit = str(self.lit.calls_left()) if self.lit is not None else "none (literature is off in this run)"
        return "\n".join([
            f"Track {self.track}. Training runs left: {self.tries - len(self.rows)} of {self.tries}.",
            f"Current best configuration (a run changes this): {json.dumps(cfg)}",
            f"Its validation scores ({'best kept run' if best else 'B0 mean over seeds'}): {json.dumps(short)}",
            f"Seed noise band (2 x B0 std): {json.dumps({k: round(v, 4) for k, v in self.noise.items()})}",
            f"Runs so far: {json.dumps(runs)}",
            f"Literature calls left before the next run: {lit}",
        ])

    # ------------------------------------------------------------------ tools of the main agent

    def _tools(self):
        from langchain_core.tools import StructuredTool, tool
        loop = self

        def run_experiment(**kw):
            return loop._run(HypothesisCard(**kw))

        @tool
        def show_state() -> str:
            """The current best configuration, its scores, all runs so far and what is left of the budget."""
            return loop._state()

        @tool
        def inspect_errors(run: int) -> str:
            """Every validation field of a finished run, worst first: martensite IoU, true and predicted
            martensite fraction. Shows whether errors are spread out or come from a few fields."""
            row = next((r for r in loop.rows if r["try"] == run), None)
            per = (row or {}).get("per_image")
            if not per:
                return f"run {run} has no per-field scores (failed, or not run yet)"
            per = sorted(per, key=lambda p: p["iou_martensite"])
            return "field  iou_martensite  true_frac  pred_frac\n" + "\n".join(
                f"{p['id']:>5}  {p['iou_martensite']:.3f}  {p['frac_gt']:.3f}  {p['frac_pred']:.3f}" for p in per)

        @tool
        def finish(summary: str) -> str:
            """End the track: the budget is spent, or another run would not teach anything. Give a short summary."""
            loop.finished = summary
            return "Finished. Reply with one short line."

        tools = [StructuredTool.from_function(
            run_experiment, name="run_experiment", args_schema=HypothesisCard,
            description="Run one experiment: menu changes plus your hypothesis card. Code checks the card (menu, not "
                        "run before, quotes verbatim from passages you read), then a reviewer checks the method; a "
                        "rejection costs no run. Uses one training run (8 min). Returns the scores, the keep decision, "
                        "the verdict on your prediction and where the errors sit."),
            show_state, inspect_errors, finish]
        if self.lit is not None:
            from mh3.literature import langchain_tools
            tools += langchain_tools(self.lit)
        return tools

    def _critique(self, card):
        from langchain_core.tools import StructuredTool
        holder = {}

        def submit_review(**kw):
            holder["obj"] = Critique(**kw)
            return "Recorded. Reply with one short line."
        tool = StructuredTool.from_function(submit_review, name="submit_review", args_schema=Critique,
                                            description="Submit your review of the proposed run.")
        self._agent("critic", [tool], f"{self._state()}\n\nProposed run (author not shown):\n"
                                      f"{card.model_dump_json(indent=1)}", SUB_CALLS["critic"])
        (self.router.succeeded if "obj" in holder else self.router.failed)("critic")
        return holder.get("obj")

    def _reject(self, problems):
        self.rejected.append(problems)
        self.emit("check", tool="submit_card", ok=False, problems=problems)
        return "Rejected, no run used. Fix these and call run_experiment again:\n- " + "\n- ".join(problems)

    def _run(self, card):
        if self.finished is not None:
            return "The track is finished."
        if len(self.rows) >= self.tries:
            return "No training runs left. Call finish with your summary."
        cfg, ref, best = self._ref()
        try:
            change, config = card_config(card, cfg)
        except ValueError as e:
            return self._reject([str(e)])
        problems, citations = [], []
        if not change or config == cfg:
            problems.append("the card changes nothing in the current best configuration")
        elif config in [r.get("config") for r in self.rows]:
            problems.append("this exact configuration was already run")
        if not card.evidence and not (card.own_reasoning or "").strip():
            problems.append("give evidence items or explain own_reasoning")
        if card.evidence and self.lit is None:
            problems.append("literature is off in this run: leave evidence empty and use own_reasoning")
        elif card.evidence:
            ev = self.lit.check_evidence([e.model_dump() | {"metric": card.metric, "direction": card.direction}
                                          for e in card.evidence])
            problems, citations = problems + ev.problems, ev.citations
        if problems:
            return self._reject(problems)
        self.emit("check", tool="submit_card", ok=True, problems=[])
        self.emit("card", card=card.model_dump())

        self.emit("step", step="critic")
        critique = self._critique(card)
        self.emit("critique", critique=critique.model_dump() if critique else None)
        # a failed reviewer call is recorded, never read as approval; check_track.py flags the run
        self.critiques.append(critique.model_dump() if critique else {"verdict": "critic_failed", "issues": []})
        if critique and critique.verdict == "revise" and not self.revised:
            self.revised = True  # one revision per run; after that the run goes ahead
            return "The reviewer asked for a revision (no run used):\n- " + "\n- ".join(critique.issues)

        row = self._train(len(self.rows) + 1, card, change, config, citations, ref, best)
        self.rows.append(row)
        append_row(self.track, row, self.results_dir)  # append, so a crash never loses earlier runs
        self.log(f"[{self.track}] run {row['try']}: {row['status']} {row['decision']} ({row['decision_reason']}); "
                 f"LLM ${row['llm']['cost_usd']:.3f}")
        self.emit("try_end", attempt=row["try"], status=row["status"], decision=row["decision"], llm=row["llm"],
                  wall_seconds=row["wall_seconds"])
        if self.lit is not None and len(self.rows) < self.tries:
            self.lit.start_try(len(self.rows) + 1)  # a fresh 4 literature calls before the next run
        self.emit("step", step="propose")
        out = {"headline": self._headline(row, ref, best)}
        out.update({k: row.get(k) for k in ("status", "decision", "decision_reason", "verdict", "errors")})
        out.update(scores=row["val"], runs_left=self.tries - len(self.rows))
        return json.dumps(out, indent=1, default=str)

    # ------------------------------------------------------------------ heat guard (GPU below MH3_MAX_GPU_C)

    @staticmethod
    def _gpu_temp():
        import subprocess
        try:
            out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                                 capture_output=True, text=True, timeout=10).stdout
            return max(float(x) for x in out.split())
        except (OSError, ValueError, subprocess.SubprocessError):
            return None  # no NVIDIA GPU: nothing to guard

    def _wait_cool(self):
        """Hold the next run until the GPU is below max_gpu_c. Waits as long as it takes."""
        limit = self.max_gpu_c
        while limit and (temp := self._gpu_temp()) is not None and temp >= limit:
            self.emit("cooldown", reason=f"GPU at {temp:.0f} C, waiting for < {limit:.0f} C before the next run")
            time.sleep(30)

    def _heat_watchdog(self, stop):
        """During training: pause the training process at the limit, resume 4 C below it."""
        try:
            import psutil
        except ImportError:
            self.emit("cooldown", reason="psutil missing: no pause during training, only the start gate")
            return
        limit, paused = self.max_gpu_c, []
        while not stop.wait(5):
            temp = self._gpu_temp()
            if temp is None:
                return
            if not paused and temp >= limit:
                paused = [p for p in psutil.process_iter(["cmdline"])
                          if any("train.py" in c for c in (p.info["cmdline"] or [])) and "--run-dir" in (p.info["cmdline"] or [])]
                for p in paused:
                    p.suspend()
                if paused:
                    self.emit("cooldown", reason=f"GPU at {temp:.0f} C: training paused")
            elif paused and temp <= limit - 4:
                for p in paused:
                    try:
                        p.resume()
                    except psutil.NoSuchProcess:
                        pass
                self.emit("cooldown", reason=f"GPU at {temp:.0f} C: training resumed")
                paused = []
        for p in paused:  # never leave a process suspended
            try:
                p.resume()
            except psutil.NoSuchProcess:
                pass

    def _headline(self, row, ref, best):
        """One line that says what happened and why decision and verdict can differ."""
        if row["status"] != "ok":
            return f"run {row['try']} failed (it counts as a run): {row['decision_reason'][:200]}"
        m = "iou_martensite"
        d, band = row["val"][m] - ref[m], self.noise.get(m, 0)
        where = f"kept run {best['try']}" if best else "B0 mean"
        return (f"run {row['try']}: {m} {row['val'][m]:.4f} vs {ref[m]:.4f} ({where}) = {d:+.4f}, "
                f"{'inside' if abs(d) <= band else 'outside'} the seed noise band ±{band:.4f}. Decision by the team "
                f"keep rule (+0.005 IoU, fraction error at most 0.5 pp worse): {row['decision'].upper()}. "
                f"Your prediction ({(row.get('verdict') or {}).get('metric')}): {(row.get('verdict') or {}).get('verdict')}.")

    def _train(self, t, card, change, config, citations, ref, best):
        self.emit("try_start", track=self.track, attempt=t, config=config, reference=ref, noise=self.noise)
        self.emit("step", step="train")
        self.emit("train_start", change=change, config=config)
        sources = [c["passage"] for c in citations] or ["own reasoning"]
        wait = self.cooldown_s - (time.time() - self._last_run_end)
        if self._last_run_end and wait > 0:
            self.emit("cooldown", seconds=round(wait))
            time.sleep(wait)
        self._wait_cool()
        stop = threading.Event()
        if self.max_gpu_c:
            threading.Thread(target=self._heat_watchdog, args=(stop,), daemon=True).start()
        if self.tracer:
            from mh3.agent.trace import watch_training
            runs = os.path.join(self.results_dir or os.environ.get("MH3_RESULTS", os.path.join(REPO, "results")), "runs")
            threading.Thread(target=watch_training, args=(self.tracer, runs, stop, time.time() - 1), daemon=True).start()
        try:
            res = self.runner(config, self.track, seed=0, idea=card.hypothesis[:120], sources=sources,
                              actor=f"agent-{self.track}", **({"results_dir": self.results_dir} if self.results_dir else {}))
        finally:
            stop.set()
            self._last_run_end = time.time()
        val = {k: v for k, v in (res.val or {}).items() if k != "per_image"} if res.val else None
        self.emit("train_end", status=res.status, run_id=res.run_id, gpu_seconds=res.gpu_seconds, val=val, error=res.error)
        row = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "track": self.track, "try": t, "seed": 0, "loop": "v2",
               "actor": f"agent-{self.track}", "human_minutes": 0, "run_id": res.run_id, "status": res.status,
               "val": val, "gpu_seconds": res.gpu_seconds, "change": change, "config": config,
               "card": card.model_dump(), "hypothesis": card.hypothesis, "sources": sources, "citations": citations,
               "critique": self.critiques, "rejected_cards": self.rejected}
        if res.status != "ok":
            row.update(decision="failed", decision_reason=(res.error or "")[-600:], verdict=None)
        else:
            keep, reason = keep_change(val, ref)
            row.update(decision="keep" if keep else "revert",
                       decision_reason=reason + (f" (vs kept run {best['try']})" if best else " (vs B0 mean over seeds)"),
                       verdict=verdict(card.model_dump(), ref, val, self.noise),
                       errors=error_pattern(res.val, ref, self.noise), per_image=res.val.get("per_image"))
            if self.lit is not None:
                row["outcomes"] = self.lit.record_outcome(t, ref, val, citations)
        self.emit("step", step="verdict")
        self.emit("verdict", decision=row["decision"], reason=row["decision_reason"], verdict=row["verdict"])
        if self.lit is not None:
            row["literature"] = self.lit.try_summary(t)
        row["llm"] = self.meter.since(self.calls0)
        row["model_choices"] = self.router.log[self.routes0:]
        row["skills_used"], row["skills_missing"] = sorted(self.skills_used), sorted(self.skills_missing)
        row["wall_seconds"] = round(time.perf_counter() - self.t0, 1)
        # the next row counts from here
        self.calls0, self.routes0, self.t0 = len(self.meter.calls), len(self.router.log), time.perf_counter()
        self.critiques, self.rejected, self.revised = [], [], False
        return row

    # ------------------------------------------------------------------ the track

    def run_track(self):
        self.rows = read_rows(self.track, self.results_dir)
        self.finished, self.revised, self.critiques, self.rejected = None, False, [], []
        self.calls0, self.routes0, self.t0 = 0, 0, time.perf_counter()
        self.emit("track_start", track=self.track, tries=self.tries, done=len(self.rows), b0_summary=self.summary_path)
        if len(self.rows) < self.tries:
            if self.lit is not None:
                self.lit.start_try(len(self.rows) + 1)
            self.emit("step", step="propose")
            self._agent("main", self._tools(), self._state() + "\n\nWork as a researcher: read, plan, run, inspect, "
                        "and plan again, in whatever order helps. Use the training runs well. Call finish when the "
                        "budget is spent or a further run would not teach anything.", MAIN_CALLS)
            if len(self.rows) < self.tries and self.finished is None:
                self.log(f"[{self.track}] the agent stopped with {self.tries - len(self.rows)} run(s) unused")
        best = best_kept(self.rows)
        self.emit("track_end", track=self.track, finished=self.finished,
                  best=best and {"try": best["try"], "change": best["change"], "val": best["val"]})
        return best
