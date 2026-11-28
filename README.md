# Simulacra



**Live demo: https://simulacra.streamlit.app/**



Built solo for Homingo Hack Days 2026, Agents track.



Type a product idea. Simulacra checks whether it already exists, collects what users actually complain about in the reviews of competing products, suggests how to make the idea different, and shows a small town of simulated people reacting to the original and the changed idea.



The point is evidence you can click. Every complaint is a quote that the code has checked against the page it came from, and every suggested angle has to point at real, numbered complaints.



## What you get for an idea



1. **A verdict:** `EXISTS`, `SIMILAR IDEA EXISTS` or `NO CLOSE MATCH FOUND`, with a quote and a link as evidence.

2. **Verified complaints:** each one with the product, the user's own words and the source link.

3. **A suggested angle:** a change to the idea, with the numbers of the complaints it fixes.

4. **A town of 12 simulated people** in three groups, with a Before / After toggle. Click a person to see what they say and which complaint it is based on.



## The problem



Most ideas already exist. Existing "does this exist?" tools stop at the answer, and a plain chatbot gives a fluent opinion with nothing behind it. Someone with an idea needs to know what already exists, what users dislike about it, and whether a change would address that, with sources they can check.



## How it works



1. **Existence check.** The idea is searched on the web. A model proposes a matching product with a word-for-word quote. The code checks that the quote appears on the page (at least 4 words, in order). A second, small model call checks that the quote really says the product offers the feature: `yes`, `partly` (reported as similar) or `no` (dropped). If a quote fails the check, the model gets one retry with the exact page text.

2. **Competitors.** Names come from the search results, and the verdict's product goes first. A model can only choose names that appear in the results, so it cannot invent a product.

3. **Complaints.** For each product the app searches for its reviews. For App Store and Play Store pages, Olostep fetches the full page, and up to 12,000 characters are read in chunks. A model extracts complaints with word-for-word quotes. The code keeps a complaint only if its quote (at least 6 words) appears in order in the page text, ignoring punctuation and markdown. Quotes ending in "..." are dropped, near-duplicates are merged, and at most 5 complaints are kept per product.

4. **Angle.** A model proposes angles that must cite complaint numbers. The code drops any angle that cites a number that does not exist, and picks the one that fixes the most complaints.

5. **The town.** A model writes 12 people in 3 groups. In code, a person's stance can change after the new angle only if the complaint they cite is one the angle fixes. Missing people are asked for again, up to 3 tries.



The design rule throughout: the model writes language, and plain code checks it.



## Tools



| Tool | Used for |

|---|---|

| Tavily | Web search |

| Groq (`openai/gpt-oss-120b` by default) | The language model |

| Olostep | Fetching full App Store and Play Store review pages |

| Streamlit | The web app |

| pytest | Tests for the quote verifier |



## Guardrails and failure handling



- The idea must be 3 to 300 characters. A short phrase blocklist refuses clearly harmful requests. It is crude: it can block innocent ideas and will not catch everything.

- The public app allows 3 live runs a day across all visitors. The count is kept in memory, so it resets when the app restarts. An idea that was already run is shown from memory instead of costing another run.

- When a run fails or a limit is reached, the page shows a plain message and the saved examples. When too few complaints are found, it shows the verdict and the complaints it has, and says why there is no town. It does not make reactions up.

- API keys are never in the repository. Locally they live in `.env`, which Git ignores. On Streamlit they live in the app's secrets.



## Evaluation



The test set is `eval/ideas.json`: 20 well-known ideas that all exist (ride hailing, flashcards, doctor booking and so on). The test measures how often the agent finds a match. Full notes are in [`eval/RESULTS.md`](eval/RESULTS.md).



| Run (model `gpt-oss-20b`) | Ideas with a match | Matches I read as clearly supported |

|---|---|---|

| 1. First full run | 16 of 20 | 12 of 16 |

| 2. After caching, one unbroken quote, checking every page | 19 of 20 | 15 of 19 |

| 3. With the support check | 14 of 17 checked (stopped at the daily token limit) | 11 of 14 |



I read each matched quote against the feature it was meant to support, with help from an AI assistant, and sorted matches into clearly supported and weak. The weak ones were real quotes that only partly supported the idea.



After later fixes (retrying the quote, a 4-word minimum for the existence check), I re-checked three ideas that had failed before: Duolingo was found as similar, Zigazoo as similar and Fiverr as the same. The full 20 have not been re-run since those fixes.



One more measurement: on one Splitwise review page, reading the first 4,000 characters gave 4 verified complaints, and reading 12,000 characters through Olostep gave 11 to 14 over two runs. That is one page, and results vary between runs.



**What this does not measure**



- All 20 ideas exist, so the test says nothing about false matches. A system that always answered "exists" would also score 20 of 20.

- Answers change between runs. The same idea gave a match in one run and none in another, even with the model's temperature set to 0, because search results and model outputs vary.

- The labels are my own reading, and one reader is not a benchmark.

- The simulated reactions have no accuracy measurement. They are a rehearsal grounded in real complaints, not a prediction.



## Known limitations



- It cannot prove an idea is new. `NO CLOSE MATCH FOUND` means nothing close was found in the pages searched, and it has missed famous products before.

- A quote being on the page does not make the claim true or complete. Complaints are what users said, not established facts about the companies. Some are feature requests or vague remarks.

- Competitor and evidence choice depends on what the search returns. It once picked an airline for a cab idea. Video and social media pages are weak evidence.

- In the town, a reaction can go slightly beyond the complaints it cites. Groups are chosen by the model.

- The place picker only changes the search wording. Reviews come from national app pages, so results are not local. A very small place or a niche idea can return too few complaints for an angle.

- Free-tier limits apply. Groq allows 200,000 tokens a day per model, and one full run uses roughly 45,000 (an estimate), so only a few live runs fit in a day.

- The saved examples were run before some of the latest fixes.



## Run it yourself (Windows)



You need Python (developed on 3.14) and free API keys from Tavily, Groq and Olostep. Olostep is optional: without it the app falls back to the page text that the search returns.



```

git clone https://github.com/sheshank346/simulacra.git

cd simulacra

python -m venv venv

venv\\Scripts\\activate

pip install -r requirements.txt

copy .env.example .env

```



Open `.env` and put your keys after the `=` signs:



```

TAVILY_API_KEY=

GROQ_API_KEY=

OLOSTEP_API_KEY=

```



Optionally add `GROQ_MODEL=openai/gpt-oss-20b` to use the other model.



Then, from the project folder:



```

streamlit run app.py

```



or from the command line:



```

python backend\\town.py "an app to track my daily water intake"

python backend\\check.py "an app to find study partners in college"

```



`town.py` runs the whole pipeline and opens the town in your browser. `check.py` runs only the existence check.



To run the tests and the evaluation:



```

pytest backend

python eval\\run_eval.py

```



The evaluation saves progress after each idea, so if the daily token limit stops it, run the same command again later and it resumes.



## Repository layout



| Path | Contents |

|---|---|

| `app.py` | The Streamlit app |

| `backend/pipeline.py` | The whole pipeline as one function |

| `backend/novelty.py` | The existence check and the model calls |

| `backend/competitors.py`, `gaps.py`, `reviews.py` | Finding competitors and extracting complaints |

| `backend/dedupe.py`, `angles.py`, `reactions.py` | Merging complaints, angles and the simulated people |

| `backend/verify.py`, `test_verify.py` | The quote verifier and its tests |

| `backend/search.py` | Tavily search with an on-disk cache |

| `backend/map_template.html` | The town page |

| `eval/` | The 20-idea test set, the runner and the results notes |

| `examples/` | Saved real runs shown in the app |



## Notes



Review quotes are short excerpts shown with a link to their source.





