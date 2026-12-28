# Reviewing Hate Crime Reports with AI

[Open the site](https://wjed.github.io/openai-demo/) · [Try the demo](https://wjed.github.io/openai-demo/Demo.html) · [Read the brief](https://wjed.github.io/openai-demo/Brief.pdf) · [Presenter guide](https://wjed.github.io/openai-demo/Presenter.html)

A fictional case takes about three minutes. A customer breaks a shop window after a dispute over a refund. The same customer made a remark about the grocer’s country shortly before the damage. What evidence supports a bias motive? What else could explain the damage?

Make an initial call, inspect a recorded Codex response or use a checklist, then decide whether to keep, revise or defer your assessment. The app highlights exact passages so you can check the reasoning. The reviewer makes every decision.

## What the prototype shows

- **Public site.** The replay runs in your browser. There is no model connection on GitHub Pages. You can also use the fixed fictional prompt in a separate chat and paste its JSON response. Only use the included example. Never enter real reports, names or private data.
- **Recorded run.** The local launcher requested GPT-6.2 Sol through Codex. The serving snapshot was unavailable. [Prompt](Interview/example/prompt.txt) · [Response](Interview/example/direct-response.json) · [Run record](Interview/example/direct-run.json) · [Test notes](output/Interview-QA.md)
- **Study proposal.** I propose a 90-day comparison of guidance and a checklist with or without an AI note. The study has not run. The historical exercise has draft labels and a length shortcut. The 132-case model scores remain blank. [Evidence and limits](https://wjed.github.io/openai-demo/Sources.html)

## Running locally

Download the [Windows and offline package](https://github.com/wjed/openai-demo/raw/main/output/Interview.zip) and extract it, or use the `Interview` folder from a clone.

1. For the offline version, open `Presenter.html` and choose **Try the demo**. Make your first call and select **Replay recorded response**.
2. For an optional fresh response on Windows, use an existing Python 3.10+ installation and a Codex CLI signed in with your own ChatGPT account. Review [the launcher](Interview/live_demo.py), open `Start Demo.cmd`, and keep its console open. Choose **Try the demo**, make a first call, then choose **Run with Codex**. Internet and your plan allowance are required. Access varies by account and CLI version.
3. The launcher binds to loopback for up to 30 minutes. It permits one fixed fictional request per launch. It does not accept report text from the browser. Close the console to stop it. A reset clears practice choices. It cannot recall a sent request or remove downloaded files.

To check the local dependencies without requesting a model response, run `& ".\Start Demo.cmd" check` from PowerShell in the extracted folder.

## Publishing

GitHub Pages serves `docs/` on `main`. After editing the presentation in `Interview/` or the landing page in `web/`, run these commands from the repository root and commit the regenerated site.

```sh
python build_site.py
python build_site.py --check
```

The build uses the Python standard library and an explicit list of static assets. It removes launcher controls and the live request code from the hosted demo. The Windows package and run notes are separate downloads in the repository.

Independent project by Will Jedrzejczak. The case is synthetic. The exercise does not establish accuracy, fairness or readiness for use. Inter and Inter Display are bundled under the [SIL Open Font License](Interview/assets/OFL-inter.txt).
