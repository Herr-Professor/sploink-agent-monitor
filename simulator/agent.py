#!/usr/bin/env python3
"""
AI Agent Simulator CLI

Generates realistic agent event streams for all 4 behavioral scenarios.
Events are sent to the monitoring API in real-time.

Usage:
    python agent.py --scenario normal
    python agent.py --scenario loop --session-id my-session
    python agent.py --scenario drift --api-url http://localhost:8000
    python agent.py --scenario failure --steps 30
    python agent.py --scenario all   # run all scenarios with interleaved timing
"""

import argparse
import asyncio
import aiohttp
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from scenarios.normal import generate_normal
from scenarios.loop import generate_loop
from scenarios.drift import generate_drift
from scenarios.failure import generate_failure


async def send_event(session: aiohttp.ClientSession, api_url: str, event: dict):
    try:
        async with session.post(f"{api_url}/api/events", json=event) as resp:
            result = await resp.json()
            status = result.get("status", "?")
            print(f"  [{status}] session={event['session_id']} step={event['step']} action={event['action']}")
    except Exception as e:
        print(f"  [error] Failed to send event: {e}")


async def run_scenario(scenario_name: str, session_id: str, api_url: str, steps: int, delay: float):
    generators = {
        "normal": generate_normal,
        "loop": generate_loop,
        "drift": generate_drift,
        "failure": generate_failure,
    }

    if scenario_name not in generators:
        print(f"Unknown scenario: {scenario_name}")
        return

    events = generators[scenario_name](session_id=session_id, num_steps=steps)
    print(f"\n[Simulator] Running '{scenario_name}' scenario — {len(events)} events → {api_url}")

    async with aiohttp.ClientSession() as http:
        for event in events:
            await send_event(http, api_url, event)
            await asyncio.sleep(delay)

    print(f"[Simulator] Done: {scenario_name} ({session_id})")


async def run_all(api_url: str, steps: int, delay: float):
    """Run all scenarios with slight interleaving to simulate concurrent sessions."""
    import uuid
    scenarios = [
        ("normal", f"session-normal-{uuid.uuid4().hex[:6]}"),
        ("loop", f"session-loop-{uuid.uuid4().hex[:6]}"),
        ("drift", f"session-drift-{uuid.uuid4().hex[:6]}"),
        ("failure", f"session-failure-{uuid.uuid4().hex[:6]}"),
    ]
    tasks = [
        run_scenario(name, sid, api_url, steps, delay + i * 0.05)
        for i, (name, sid) in enumerate(scenarios)
    ]
    await asyncio.gather(*tasks)


def main():
    parser = argparse.ArgumentParser(description="Agent behavior simulator")
    parser.add_argument("--scenario", choices=["normal", "loop", "drift", "failure", "all"], required=True)
    parser.add_argument("--session-id", default=None)
    parser.add_argument("--api-url", default="http://localhost:8000")
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--delay", type=float, default=0.1, help="Seconds between events")
    args = parser.parse_args()

    import uuid
    session_id = args.session_id or f"session-{args.scenario}-{uuid.uuid4().hex[:8]}"

    if args.scenario == "all":
        asyncio.run(run_all(args.api_url, args.steps, args.delay))
    else:
        asyncio.run(run_scenario(args.scenario, session_id, args.api_url, args.steps, args.delay))


if __name__ == "__main__":
    main()
