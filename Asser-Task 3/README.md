# Prompt Cost Comparator

Lab 3 desktop application for comparing a basic prompt and a guided prompt on the same topic. It sends two requests to the OpenAI Chat Completions API using the same model and settings. The GUI shows the generated answers, API-reported token counts, estimated cost per call, and the cost difference.

## Run on Windows

Open this folder in VS Code and run the following from its PowerShell terminal. Skip the first command if the local environment already exists.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe main.py
```

Python's Tkinter must be installed. The project uses Python's standard library, so there are no third-party packages to install.

If a local `.env` is missing, copy `.env.example` to `.env` and set `OPENAI_API_KEY` to the course-provided OpenAI key. Keep `.env` private. Enter a topic such as **Edge Computing** and click **Compare prompts**.

## How cost is calculated

`comparator.py` reads each response's `usage` object. It applies the [GPT-6 Luna standard text rates](https://developers.openai.com/api/docs/models/gpt-6-luna) of USD 0.10 per million uncached input tokens, USD 0.01 per million cached input tokens, and USD 0.50 per million output tokens. The figures are estimates based on the rates in the script and the token counts for that run. The cost difference is the guided prompt cost minus the basic prompt cost.

Review both responses to judge which explains the topic more clearly. The cost comparison does not score answer quality.
