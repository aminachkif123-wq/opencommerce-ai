# OpenCommerce AI

A free, local-first toolkit for independent ecommerce merchants. Draft honest product copy, improve on-page metadata, plan content, review a store manually, and calculate order contribution margins. No cloud API keys, paid services, account or Python packages required.

## Features

| Tool | Offline mode | Optional local AI |
| --- | --- | --- |
| Product copy | Structured copy draft | Rewrite with Ollama |
| SEO review | Metadata draft and basic checks | Improve wording and suggestions |
| Store checklist | Manual review checklist | Tailor suggestions to your notes |
| Content ideas | Five practical content concepts | Tailor concepts to your product |
| Profit calculator | Exact decimal arithmetic | Not needed |

Offline mode is deterministic: it uses templates and calculations, not a language model. AI mode requires a locally installed Ollama model. This project does not crawl websites, validate claims, or guarantee search ranking or sales.

## Quick start

Requires Python 3.10+ and a modern browser. No pip install needed.

On Windows:
```powershell
py app.py
```
On macOS/Linux:
```sh
python3 app.py
```

Open **http://127.0.0.1:8765**. To use another port, add `--port 9000`. Stop with Ctrl+C.

### Optional: real local AI

Install Ollama from https://ollama.com/. For low-memory devices, start with a small model:

```sh
ollama pull qwen2.5:1.5b
```

Ensure Ollama is running, click the connection status in the app to refresh installed models, select one, and enable local AI. First generation may take time depending on hardware. Model downloads require internet; generation is local when using installed local models. Model licensing is separate from this project's MIT license. Don't select any cloud-backed model.

## Privacy and limitations

The web server binds to loopback only; requests are processed locally and only sent to a loopback Ollama endpoint when explicitly enabled. No tracking, analytics or persistent storage is built in. Keep Ollama private, do not expose the app directly to the internet, and review AI-generated claims before publication. See [architecture](docs/ARCHITECTURE.md).

## Tests

```sh
python -m unittest discover -s tests -v
```

The test suite includes calculation, validation, API and mocked local-AI integration tests. A running Ollama instance is not required for automated tests.

## Project status

Initial open-source release (v0.1.0). Intended for individuals and small businesses who want practical ecommerce tools without recurring API fees. Adoption and download figures have not yet been measured. Contributions, bug reports and feedback are welcome.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). See the [usage guide](docs/USAGE.md) and [roadmap](docs/ROADMAP.md).

## License

MIT — see [LICENSE](LICENSE).
