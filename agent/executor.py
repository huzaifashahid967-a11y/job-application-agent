import logging

from agent.llm import chat
from agent.prompts import build_system_prompt
from agent.json_utils import extract_json
from tools.registry import TOOLS

logger = logging.getLogger(__name__)


def _parse_action(raw_content):
    """Thin wrapper kept for naming clarity at call sites in this file."""
    return extract_json(raw_content)


class AgentExecutor:
    """
    Runs a multi-step ReAct loop: at each step the LLM sees the results of
    every prior tool call and decides the single next action (call a tool,
    or declare itself done), until it signals completion or MAX_STEPS is
    hit as a safety cap against infinite loops.

    This replaces the earlier single-shot version (one reasoning call, one
    tool call, one final answer) with genuine multi-turn tool orchestration
    across all five tools in tools/registry.py — the agent decides the
    order and which tools to call, not a hardcoded sequence.
    """

    MAX_STEPS = 8

    def run(self, job_url):
        state = {"job_url": job_url}

        messages = [
            {"role": "system", "content": build_system_prompt()},
            {
                "role": "user",
                "content": (
                    "Generate a complete application package (job context, "
                    f"CV context, cover letter, resume, ATS analysis) for this "
                    f"job posting: {job_url}"
                ),
            },
        ]

        steps_log = []

        for step in range(self.MAX_STEPS):
            response = chat(messages)
            raw_content = response.content

            action = _parse_action(raw_content)

            if action is None:
                logger.warning(f"Step {step}: unparseable agent response: {raw_content[:200]!r}")
                messages.append({"role": "assistant", "content": raw_content})
                messages.append({
                    "role": "user",
                    "content": "Your last response wasn't valid JSON. Respond with ONLY the JSON object as instructed.",
                })
                steps_log.append({"step": step, "error": "unparseable_response"})
                continue

            if action.get("final"):
                steps_log.append({"step": step, "final": True, "thought": action.get("thought")})
                break

            tool_name = action.get("tool")
            tool_input = action.get("input")
            tool_entry = TOOLS.get(tool_name)

            if not tool_entry:
                result = f"Error: unknown tool '{tool_name}'. Available tools: {', '.join(TOOLS.keys())}"
            else:
                try:
                    result = tool_entry["function"](tool_input, state)
                except Exception as e:
                    logger.exception(f"Tool '{tool_name}' raised an exception")
                    result = f"Error executing {tool_name}: {e}"

            logger.info(f"Step {step}: tool={tool_name} input={tool_input!r} -> {result}")
            steps_log.append({"step": step, "tool": tool_name, "input": tool_input, "result": result})

            messages.append({"role": "assistant", "content": raw_content})
            messages.append({"role": "user", "content": f"Tool result: {result}"})
        else:
            logger.warning(f"AgentExecutor hit MAX_STEPS ({self.MAX_STEPS}) without a 'final' signal.")

        return state, steps_log
