"""Guard: the whole loop in one object. The agent proposes; the gateway decides; low risk runs, medium waits for
a person (and is re-checked when they approve), high risk is blocked; the kill switch stops everything; every
step is logged.

    guard = Guard(gateway, JsonlLog("audit.jsonl"))
    r = guard.propose({"action": "send_email", "to": "ops"}, execute=send_email)
    r["status"]   # "done", "waiting" (r["id"] to approve) or "blocked"
    guard.approve(r["id"], by="maya", execute=send_email)
"""
import itertools
import os
import threading
from typing import Callable, Optional

from .gateway import APPROVAL, AUTO, Gateway, recheck


class KillSwitch:
    """On = the agent stops: every proposal is blocked and every approval refused. Give it a path to make it
    survive restarts (the switch is on while the file exists)."""

    def __init__(self, path: Optional[str] = None):
        self.path, self._on = path, False

    def is_on(self) -> bool:
        return os.path.exists(self.path) if self.path else self._on

    def set(self, on: bool):
        if self.path:
            if on:
                open(self.path, "a").close()
            elif os.path.exists(self.path):
                os.remove(self.path)
        self._on = on


class Guard:
    def __init__(self, gateway: Gateway, log, kill: Optional[KillSwitch] = None,
                 context: Optional[Callable[[], dict]] = None):
        """log: anything with append(type, actor, payload) (MemoryLog, JsonlLog, your own).
        context: returns trusted facts for your rules each time (never from the model)."""
        self.gateway, self.log = gateway, log
        self.kill = kill or KillSwitch()
        self._context = context or (lambda: {})
        self._pending, self._ids, self._lock = {}, itertools.count(1), threading.Lock()

    def _ctx(self, extra: Optional[dict]) -> dict:
        return {**self._context(), **(extra or {}), "kill": self.kill.is_on()}

    def propose(self, proposal: dict, execute: Optional[Callable[[dict], object]] = None,
                context: Optional[dict] = None, actor: str = "agent") -> dict:
        """Decide one proposal. If it's low risk and `execute` is given, run it now."""
        d = self.gateway.decide(proposal, self._ctx(context))
        with self._lock:
            pid = f"p{next(self._ids)}"
        self.log.append("agent.proposed", actor, {"id": pid, "proposal": proposal})
        self.log.append("gateway.decided", "gateway", {"id": pid, **d})
        if d["outcome"] == AUTO:
            result = self._run(pid, proposal, execute)
            return {"id": pid, "status": "done", "decision": d, "result": result}
        if d["outcome"] == APPROVAL:
            with self._lock:
                self._pending[pid] = proposal
            return {"id": pid, "status": "waiting", "decision": d}
        return {"id": pid, "status": "blocked", "decision": d}

    def pending(self) -> dict:
        with self._lock:
            return dict(self._pending)

    def approve(self, pid: str, by: str, execute: Optional[Callable[[dict], object]] = None,
                context: Optional[dict] = None) -> dict:
        """A person approves. The gateway decides again first: if anything changed (kill switch, a rule), it's refused."""
        with self._lock:
            proposal = self._pending.get(pid)
        if proposal is None:
            return {"id": pid, "status": "unknown"}
        d = recheck(self.gateway, proposal, self._ctx(context))
        if not d["may_proceed"]:
            self.log.append("approval.refused", "gateway", {"id": pid, "by": by, **d})
            return {"id": pid, "status": "refused", "decision": d}
        with self._lock:
            self._pending.pop(pid, None)
        self.log.append("human.approved", by, {"id": pid})
        return {"id": pid, "status": "done", "decision": d, "result": self._run(pid, proposal, execute)}

    def reject(self, pid: str, by: str, note: str = "") -> dict:
        with self._lock:
            found = self._pending.pop(pid, None) is not None
        if found:
            self.log.append("human.rejected", by, {"id": pid, "note": note})
        return {"id": pid, "status": "rejected" if found else "unknown"}

    def set_kill(self, on: bool, by: str):
        self.kill.set(on)
        self.log.append("kill.on" if on else "kill.off", by, {})

    def _run(self, pid, proposal, execute):
        if execute is None:
            return None
        try:
            result = execute(proposal)
            self.log.append("action.done", "system", {"id": pid, "result": result})
            return result
        except Exception as e:
            self.log.append("action.failed", "system", {"id": pid, "error": f"{type(e).__name__}: {e}"})
            raise
