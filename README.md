# Syracuse Bus Helper

A chat assistant that answers Centro bus questions for Syracuse University students, using the real Centro fall schedule. It was built for a student without a car and says "I don't know" when the data does not have the answer.

**Live demo:** https://subusassistance.streamlit.app/
**Authors:** Lakeitha Beal and Yves Byiringiro (IST736, Syracuse University)

## What it does
- Finds stops by name, street or place (for example, Destiny USA, Hinds Hall, Price Rite).
- Gives next departures for a stop, with service dates checked.
- Plans a trip with a direct bus or one transfer, including walking distance.
- Answers short questions about fares and student ID from our notes.

## How it works
1. A student asks a question in a Streamlit chat.
2. The model (OpenAI gpt-4o-mini) chooses a tool.
3. The tool reads the Centro schedule files and returns exact rows.
4. The model explains the result and adds no facts of its own.

**Why tools for the schedule:** a bus time must be exact, and similar text is not the same as the right time.
**Why chunking for the notes:** fares, ID rules and places are short pieces of plain text, so we use small chunks and rank them by similarity (see Testing).

## Tools
find_stops, routes_at_stop, next_departures, find_place, find_address, stops_near, plan_trip.

## Data
- `data/`: Centro GTFS fall schedule (valid 2026-09-07 to 2027-02-28): 90 routes, 5,546 stops, about 213,000 stop times.
- `data/places.csv`: 50 campus and local places with coordinates.
- `notes.md`: verified notes on fares and student ID. [Add the date you checked them.]

## Repo layout
```
app.py            Streamlit chat app
assistant.py      Model, prompt rules and tool definitions
gtfs_tools.py     Schedule lookups and the trip planner
notes.md          Fare and ID notes
data/             Schedule files and places.csv
tests/            Test module and Colab experiment
requirements.txt  Python packages
```

## How to run
1. Install Python 3.10 or newer.
2. `pip install -r requirements.txt`
3. Set your OpenAI key in the terminal (never put it in a file):
   - Mac or Linux: `export OPENAI_API_KEY="your key"`
   - Windows PowerShell: `$env:OPENAI_API_KEY="your key"`
4. `streamlit run app.py`
5. On Streamlit Community Cloud, add the key under **Advanced settings > Secrets** as `OPENAI_API_KEY = "your key"`.

Example questions:
- How do I get to Destiny USA?
- Which bus goes to the airport?
- When is the next bus from Marshall Street?
- How much is the fare with my student ID?

The app limits each session to 25 questions to control cost.

## Testing and results

Run from the repo root:

    python tests/test_bushelper.py           # offline tests, no API key needed
    python tests/test_bushelper.py --live    # asks 6 questions to the helper and to a plain chatbot (needs OPENAI_API_KEY)

**Offline tests (7 of 7 pass):** feed coverage, stop search (including a made-up place), places (Hinds Hall, Price Rite), next departures, and the trip planner.

**Live comparison (6 questions, scored by hand from 1 to 5, where 5 is best; scores are in `tests/live_results.csv`):**

| Question | Helper | Plain chatbot |
|---|---|---|
| How do I get to Destiny USA? | 1 | 4 |
| Which bus goes to the airport? | 3 | 2 |
| How do I get to Hinds Hall? | 1 | 2 |
| How do I get to Price Rite? | 1 | 1 |
| How much is the fare with my student ID? | 5 | 1 |
| When is the next bus from Marshall Street? | 3 | 1 |
| **Average** | **2.3** | **1.8** |

What we saw:
- The helper did best on the fare question (5), which it answered from our notes.
- On the airport and Marshall Street questions it used real schedule data, with some extra stops mixed into the airport answer.
- On three place questions (Destiny USA, Hinds Hall, Price Rite) it asked for the starting location first, so it scored low.
- The plain chatbot gave generic directions for Destiny USA but used none of our data, and otherwise asked for more information.

**Limits:** this is a small test (6 questions) with a subjective 1 to 5 scale, so it supports the design but is not a full benchmark.

**Chunking experiment (Colab, `tests/rag_experiment.ipynb`):** 60-word chunks with a 15-word overlap, top 3 chunks. The right chunk was in the top 3 for 4 of 4 test questions, at about 320 tokens per question.
## Limits and next steps
- Schedule only, with no live bus positions.
- Walking distance is straight-line, and trips allow one transfer at most.
- Routes from nearby stops can still be mixed in one answer.
- Next: live Centro bus tracking, more campus places, and a full comparison against the plain chatbot.

## Reflections
- Tools beat chunking for exact schedule data, and chunking worked well for short notes.
- Testing found real errors (Destiny USA not found, a trip ending 352 m from the destination), which led to fixes in search and trip ranking.
- Ask Maps is stronger overall because it has more data and live information. Our helper stays tied to the official schedule.

## Credits
Centro (schedule data), OpenStreetMap Nominatim (addresses), OpenAI, BAAI bge-small-en-v1.5, Streamlit.
