# Reviewing Hate Crime Reports with AI
## Execution record

Will Jedrzejczak · Personal demonstration · Fictional case Grocer-01

Open the [five-page brief](../Interview/Brief.pdf), [presenter](../Interview/Presenter.html) or [run record](../Interview/example/direct-run.json). The [screen capture](Interview-Live-Run.png) shows the actual direct response during the live test. The input, original reply and run metadata are in the Interview/example folder. The exact recorded reply is in direct-response.json. The older example is retained separately in response.json.

### One live request

An automated local Chrome walkthrough used the Python launcher's loopback handler, clicked Run with Codex and invoked Codex CLI 0.180.0-alpha.5.1 with the requested model gpt-6.2-sol. The CLI reported a completed turn containing one agent message, with no tool event observed. No API key, installation, new sign-in, agency connection or benchmark run was used. The model name is the request parameter. The exact served snapshot and seed were unavailable.

The launcher read a single fixed fictional prompt. The browser supplied no request body. Neither the simulated starting entry nor the test selections were in that prompt. The CLI reused the existing ChatGPT session. Codex may supply its own system context. The service interaction uses the plan allowance. Local UTC clock readings on 26 December 2026 were 23:26:03 and 23:26:07. These times and the file hashes are local observations, not authentication or a latency estimate.

Both quotes matched unique nonoverlapping spans at [47,91) and [246,295) using zero-based offsets excluding the end. The browser displayed both highlights, passed through the final decision and downloaded a practice record with the exact response. The automated test started at 88, selected 88 before the note, then selected 99 and reset. These were interface test inputs. Nobody independently adjudicated the case. A reviewer could disagree with both the note and those selections.

### Packaged checks

The final package includes the live result as its offline replay. The live run preceded the final replay, documentation and launcher preflight edits. We did not consume another request in the final extraction.

- Verified 16 archive members against the local files. Checked 53 local HTML link and asset references. All three page types and the brief opened. No automatic external web requests were observed in offline browser runs. External citations are navigation links and were not exhaustively click-tested.
- Inspected all five PDF renderings. Matched the report and five model fields on page 3 against the actual artifacts, allowing for line wraps. The table on page 4 uses the frozen counts. Verified the underlying evidence input hashes. No model was scored on the 132 cases.
- Offline Chrome at 1366 × 768, 390 × 844 and 320 × 640 covered initial and final choices, both starting entries, recorded highlights, comparison, JSON paste and rejection of an altered quote, abstention, checklist, practice download, reset and navigation. The narrow sizes were emulated in a desktop browser.
- Tested the extracted launcher's check mode with the existing sign-in. The final temporary server and browser ran with synthetic success and failure fixtures, including the explicit switch to replay. A direct manual double-click in a separate Windows desktop session was not tested.
- The server rejected an invalid host, nonempty input, wrong origin, missing header, query string and repeat request. The Python response validator accepted the saved output and abstention and rejected seven malformed or altered fixtures. This is a bounded functional check, not a security or accessibility audit.

### Repeat locally

Open Interview/Start Demo.cmd on this Windows computer and keep its window open. Choose Try the demo, make a first call and choose Run with Codex. After one attempt, a new request needs a new launch. The page can also replay without consuming a request. The local server stops after 30 minutes or when you close its console. A reset cannot recall a sent request. Downloaded reviews are ordinary files. No real data belongs in this prototype.

For a readiness check without requesting a response, run `& ".\Start Demo.cmd" check` in PowerShell from the extracted Interview folder. For offline use, open Presenter.html directly. Only the recorded replay is guaranteed to match page 3. A fresh response may differ, abstain, fail a local check or be unavailable.

### Limits

The two proposed study groups have not been run. This exercise cannot estimate changes in error rates, time, fairness, or national prevalence. A model can quote accurately and interpret incorrectly. Agency use requires separate review, including [OpenAI review and approval for law enforcement](https://openai.com/policies/usage-policies/). No real-world deployment, sharing or submission occurred in this stage.
