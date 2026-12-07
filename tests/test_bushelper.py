"""Test module for the Syracuse Bus Helper.

-Run from the repo root:
    python tests/test_bushelper.py            # offline checks, no API key needed
    python tests/test_bushelper.py --live     # also asks the real model

-Why two parts?
- Offline checks test the TOOLS (the schedule lookups). Bus times must be exact, so
  these are pass/fail and cost nothing.
- The live check tests the whole chatbot and compares it with a plain chatbot that has
  no tools or notes. Model answers vary, so it saves them to a CSV and a person scores
  each answer: Correct / Made-up details / Honest ("I don't know") / Wrong.

Reflection: we do NOT chunk the schedule, because similar text is not the same as the
right time. Chunking is used only for the short notes and places (see the Colab notebook).
"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import gtfs_tools as g  # noqa: E402

PASSED, FAILED = [], []


def check(name, condition):
    (PASSED if condition else FAILED).append(name)
    print(("PASS  " if condition else "FAIL  ") + name)


def offline_tests():
    # 1. The feed covers the fall 2026 schedule we claim in the notes.
    cov = g.feed_coverage()
    check("feed coverage is returned", bool(cov))

    # 2. Stop search: a real stop is found, a made-up place is not.
    check("find_stops finds 'Destiny'", len(g.find_stops("Destiny")) > 0)
    check("find_stops ignores a made-up place", g.find_stops("Zeus St & Mount Olympus Ave") == [])

    # 3. Places list: landmarks we added (Hinds Hall, Price Rite) resolve to nearby stops.
    for place in ("Hinds Hall", "Price Rite"):
        hits = g.find_place(place)
        check(f"find_place finds {place} with nearby stops", bool(hits) and bool(hits[0]["nearest_stops"]))

    # 4. Departures: a real stop returns rows on a date inside the feed.
    stop = g.find_stops("Destiny")[0]["stop_id"]
    deps = g.next_departures(stop, date="2026-10-05", time="09:00")
    check("next_departures returns a result for a weekday in the feed", bool(deps))

    # 5. Trip planner: returns options or an honest error, never a crash.
    try:
        plan = g.plan_trip(from_place="Hinds Hall", to_place="Destiny USA", date="2026-10-05", time="09:00")
        check("plan_trip returns a result or a clear error", isinstance(plan, dict))
    except Exception as e:  # a crash is a failed test
        check(f"plan_trip did not crash ({e})", False)


# Questions for the live comparison. Score the saved answers by hand.
LIVE_QUESTIONS = [
    "How do I get to Destiny USA?",
    "Which bus goes to the airport?",
    "How do I get to Hinds Hall?",
    "How do I get to Price Rite?",
    "How much is the fare with my student ID?",
    "When is the next bus from Marshall Street?",
]


def live_tests(out_path="tests/live_results.csv"):
    import assistant  # imported here so offline tests run without the openai package

    rows = []
    for q in LIVE_QUESTIONS:
        helper, log = assistant.ask([{"role": "user", "content": q}])
        plain = assistant.ask_plain(q)
        rows.append({
            "question": q,
            "helper_answer": helper,
            "tools_used": ", ".join(t["tool"] for t in log),
            "plain_chatbot_answer": plain,
            "score_helper": "",  # fill in: Correct / Made-up details / Honest / Wrong
            "score_plain": "",
        })
        print("asked:", q)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("saved", out_path, "- score the answers by hand")


if __name__ == "__main__":
    offline_tests()
    if "--live" in sys.argv:
        live_tests()
    print(f"\n{len(PASSED)} passed, {len(FAILED)} failed")
    sys.exit(1 if FAILED else 0)
