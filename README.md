# Reviewing Hate Crime Reports with AI

[Explore the case study](https://wjed.github.io/openai-demo/) · [Review the case](https://wjed.github.io/openai-demo/Demo.html) · [Read the brief](https://wjed.github.io/openai-demo/Brief.pdf) · [Evidence and methods](https://wjed.github.io/openai-demo/Sources.html)

A customer breaks a shop window after a dispute over a refund. Ten minutes before the damage, the customer made a remark about the grocer’s country. Could both motives have played a part?

Read the fictional report, make an initial assessment and compare it with a recorded AI response or a checklist. The app verifies the quoted text. You decide what the evidence supports. No decision changes an official record.

## Evidence and limits

The original request specified GPT-6.2 Sol through Codex. The exact serving snapshot was unavailable. The [response](app/example/direct-response.json) and [record](app/example/direct-run.json) are preserved. The [template for new responses](app/example/review.txt) uses a revised opening sentence and the same fictional passage. Its hash differs from the original input hash in the record.

The [proposed study](https://wjed.github.io/openai-demo/Sources.html#study) would compare two groups using the same guidance and checklist, with only one group seeing an AI note. The study has not run. The historical benchmark has unvalidated labels and a length shortcut. The 132-case model scores remain blank.

## Local version

The website runs entirely in the browser and makes no model requests. Use only the included fictional example. Never enter real reports or personal data.

The [downloadable edition](https://github.com/wjed/openai-demo/raw/main/output/Reporting-Review.zip) also works offline. Extract the ZIP and open `index.html`. For a new response on Windows, [the optional launcher](app/live_demo.py) uses Python 3.10+ and a Codex CLI already signed in with your own ChatGPT account. Open `Start Demo.cmd` and choose **Run with Codex** after the initial assessment. It uses internet and your plan allowance. The temporary loopback session accepts one fixed request per launch and stops after 30 minutes or when the console closes.

## Development

The application source is in `app/`. The static GitHub Pages build in `docs/` omits the local launcher and live request code. Use Python 3 to regenerate the site and ZIP, then verify the assets and recorded response.

```sh
python build_site.py
python build_site.py --check
```

Independent case study by Will Jedrzejczak. Inter and Inter Display are included under the [SIL Open Font License](app/assets/OFL-inter.txt).
