"""Count stored decisions after a failed save in CrewAI memory, per way of trying again.

Usage: python 2027-01-01-crewai-retry-boundary.py [results.json]
Needs: pip install crewai==1.15.56 lancedb==0.42.1. No network, no API key.
The model and the embeddings are scripted, LanceDB is real. Errors are injected.
"""

import json
import os
import subprocess
import sys
import tempfile
from importlib.metadata import version
from unittest.mock import patch

os.environ.update(CREWAI_DISABLE_TELEMETRY="true", OTEL_SDK_DISABLED="true",
                  CREWAI_TRACING_ENABLED="false", CREWAI_TESTING="true")

from crewai import Agent, BaseLLM
from crewai.memory.analyze import ConsolidationAction, ConsolidationPlan
from crewai.memory.encoding_flow import EncodingFlow
from crewai.memory.storage.lancedb_storage import LanceDBStorage
from crewai.memory.types import MemoryRecord
from crewai.memory.unified_memory import Memory

OLD, NEW = "Delivery is on Friday", "Delivery is on Monday"
FIELDS = {"scope": "/", "categories": [], "importance": 0.5}
RUNS = 3


class ScriptedModel(BaseLLM):
    """Deletes Friday. Inserts Monday always ("insert") or only if absent ("recognise")."""

    policy: str = "insert"
    native_tools: bool = False
    turns: int = 0

    def supports_function_calling(self):
        return self.native_tools

    def call(self, messages, tools=None, callbacks=None, available_functions=None,
             from_task=None, from_agent=None, response_model=None):
        text = messages if isinstance(messages, str) else str(messages)
        if "id=friday" in text or "| scope=" in text:  # consolidation prompt
            seen = f"content: {NEW}" in text
            actions = [ConsolidationAction(action="delete", record_id="friday")]
            return ConsolidationPlan(
                actions=actions if "id=friday" in text else [],
                insert_new=not (seen and self.policy == "recognise"),
            ).model_dump_json()
        self.turns += 1  # agent loop: ask for exactly one save, then finish
        if self.turns > 1:
            return "Thought: I now know the final answer\nFinal Answer: done"
        if self.native_tools:
            return [{"id": "call_1", "type": "function", "function": {
                "name": "save_to_memory", "arguments": json.dumps({"contents": [NEW]})}}]
        return ("Thought: save it\nAction: save_to_memory\nAction Input: "
                + json.dumps({"contents": [NEW]}))


def open_memory(path, policy):
    storage = LanceDBStorage(path=path, vector_dim=2, compact_every=0)
    memory = Memory(storage=storage, llm=ScriptedModel(model="scripted", policy=policy),
                    embedder=lambda texts: [[1.0, 0.0] for _ in texts])
    return memory, storage


def fail_once(storage, fault):
    """Make one storage call raise, before or after its effect. "always" never recovers."""
    method, moment = fault.split()
    real, calls = getattr(storage, method), []

    def wrapper(*args, **kwargs):
        calls.append(1)
        if len(calls) > 1 and moment != "always":
            return real(*args, **kwargs)
        if moment != "before":
            real(*args, **kwargs)
        raise OSError("injected")

    return patch.object(storage, method, side_effect=wrapper)


def save_with_key(memory, key):
    """Experiment, not a recipe: tag the decision, save, keep one record per tag."""
    memory.remember(NEW, metadata={"decision_id": key}, **FIELDS)
    tagged = {r.id for r in memory.list_records(limit=10_000)
              if r.metadata.get("decision_id") == key and r.content == NEW}
    if extra := sorted(tagged)[1:]:
        memory.forget(record_ids=extra)


def count(storage):
    texts = [r.content for r in storage.list_records()]
    return {"monday": texts.count(NEW), "friday": texts.count(OLD)}


def run(fault, retry, policy):
    with tempfile.TemporaryDirectory() as path:
        memory, storage = open_memory(path, policy)
        storage.save([MemoryRecord(id="friday", content=OLD, embedding=[1.0, 0.0])])
        flow = EncodingFlow(storage=storage, llm=memory._llm, embedder=memory._embedder,
                            config=memory._config)

        def first():
            if retry == "caller key":
                save_with_key(memory, "order-1")
            elif retry in ("fresh remember()", "no retry"):
                memory.remember(NEW, **FIELDS)
            else:
                flow.kickoff(inputs={"items": [{"content": NEW, **FIELDS}]})

        if retry.startswith("agent"):
            from crewai.tools.memory_tools import create_memory_tools
            tool = create_memory_tools(memory)[1]
            # The tool sends no scope, so skip field analysis: it is not under test.
            remember = memory.remember
            model = ScriptedModel(model="scripted", native_tools=retry == "agent, native tools")
            worker = Agent(role="r", goal="g", backstory="b", llm=model, tools=[tool])
            with patch.object(Memory, "remember", lambda self, c: remember(c, **FIELDS)), \
                    fail_once(storage, fault):
                worker.kickoff("Save the new delivery day.")
            return {**count(storage), "model_turns": model.turns}

        if retry.startswith("new process"):  # the first process dies, nothing in RAM survives
            keyed = retry.endswith("caller key")
            code = subprocess.run([sys.executable, __file__, "--die", path, fault, policy,
                                   "key" if keyed else ""]).returncode
            assert code == 9, code
            memory, storage = open_memory(path, policy)
            save_with_key(memory, "order-1") if keyed else memory.remember(NEW, **FIELDS)
            return count(storage)

        try:
            with fail_once(storage, fault):
                first()
            raise AssertionError("the injected error did not surface")
        except OSError:
            pass
        if retry == "no retry":
            return count(storage)
        {"same flow, execute_plans()": flow.execute_plans, "same flow, new kickoff()": flow.kickoff}.get(
            retry, first)()
        return count(storage)


def die(path, fault, policy, keyed):
    memory, storage = open_memory(path, policy)
    method, moment = fault.split()
    real = getattr(storage, method)

    def wrapper(*args, **kwargs):
        if moment == "after":
            real(*args, **kwargs)
        os._exit(9)

    with patch.object(storage, method, side_effect=wrapper):
        save_with_key(memory, "order-1") if keyed else memory.remember(NEW, **FIELDS)


def two_decisions(policy, keyed):
    """No failure: the same sentence is decided twice, on purpose. Two records are correct."""
    with tempfile.TemporaryDirectory() as path:
        memory, storage = open_memory(path, policy)
        for key in ("order-1", "order-2"):
            save_with_key(memory, key) if keyed else memory.remember(NEW, **FIELDS)
        return count(storage)


FAULTS = ["save before", "save after", "delete before", "delete after"]
RETRIES = ["no retry", "same flow, execute_plans()", "same flow, new kickoff()", "fresh remember()",
           "new process", "caller key", "new process, caller key", "agent, text tools", "agent, native tools"]


def main():
    fixed = "pending_record_id" in __import__(
        "crewai.memory.encoding_flow", fromlist=["ItemState"]).ItemState.model_fields
    rows = []

    def add(fault, retry, policy, call):
        seen = [call() for _ in range(RUNS)]
        rows.append({"error": fault, "retry": retry, "plan": policy, "runs": seen})
        same = "" if all(s == seen[0] for s in seen) else "  RUNS DIFFER"
        print(f"{policy:10}{fault:15}{retry:28}{seen[0]}{same}", flush=True)

    for policy in ("insert", "recognise"):
        for retry in RETRIES:
            for fault in FAULTS:
                add(fault, retry, policy, lambda: run(fault, retry, policy))
        for retry in RETRIES[-2:]:
            add("save always", retry, policy, lambda: run("save always", retry, policy))
        for keyed in (False, True):
            add("none", "two decisions, " + ("two keys" if keyed else "no key"), policy,
                lambda: two_decisions(policy, keyed))
    out = {"crewai": version("crewai"), "lancedb": version("lancedb"),
           "python": sys.version.split()[0], "pr_11768": fixed, "rows": rows}
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w") as f:
            json.dump(out, f, indent=1)
            f.write("\n")


if __name__ == "__main__":
    die(*sys.argv[2:]) if sys.argv[1:2] == ["--die"] else main()
