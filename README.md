# CodeMate — AI Coding Assistant

CodeMate is a locally run AI coding assistant built with **Streamlit** and **Ollama**. It provides a chat interface for programming questions, debugging help, code explanations, and computer-science learning. The redesigned interface uses a dark, IDE-inspired theme.

> **Local-first:** prompts are sent to the Ollama service running on your machine. You must install and start Ollama and download at least one model before using the app.

## Features

- Clean, responsive Streamlit chat interface.
- Sign up and log in with a local user profile.
- Select an installed Ollama model from the sidebar.
- Stream responses from the local model.
- Keep separate chat histories for local user accounts.
- Start new chats, revisit previous chats, and delete or clear chat history.
- Optional chat auto-save.
- Coding-focused system instructions for programming and computer-science help.
- Reuses the existing `user_data.json` data format when upgrading from the earlier version.

## Tech stack

- Python
- Streamlit
- Ollama
- JSON file storage

## Requirements

- Windows, macOS, or Linux
- Python 3.10 or newer
- Git
- [Ollama](https://ollama.com/) installed and running
- At least one Ollama model downloaded

## Installation and setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
```

Replace the URL with your repository URL.

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Python dependencies

If the repository contains `requirements.txt`:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you are setting up the app before creating a requirements file:

```bash
pip install streamlit ollama
```

### 4. Install and start Ollama

Install Ollama from [ollama.com](https://ollama.com/), then open a terminal and download a model. For example:

```bash
ollama pull qwen3
```

You can use another model supported by your Ollama installation. The model must be downloaded locally before selecting it in CodeMate.

Check that Ollama is available:

```bash
ollama list
```

On most desktop installations, Ollama runs as a background service. If it is not running, start the Ollama application or run:

```bash
ollama serve
```

Keep the Ollama service running while using the app.

### 5. Run CodeMate

Run the redesigned app:

```bash
streamlit run codingchatbot_redesigned.py
```

If you have renamed the redesigned file to `codingchatbot.py`, run:

```bash
streamlit run codingchatbot.py
```

Streamlit will print a local URL, usually:

```text
http://localhost:8501
```

Open that address in your browser.

## Project structure

A typical project directory looks like this:

```text
your-repository/
├── codingchatbot_redesigned.py   # Redesigned Streamlit application
├── codingchatbot.py              # Original app, if you keep it
├── requirements.txt              # Python dependencies
├── user_data.json                # Local user accounts and chat history (created at runtime)
├── .gitignore
└── README.md
```

Your exact files may differ depending on whether you keep the original application file.

## First-time use

1. Start Ollama and confirm that a model appears in `ollama list`.
2. Start CodeMate using Streamlit.
3. Create a local account from the sign-up screen.
4. Select an installed model in the sidebar.
5. Ask a programming question in the chat input.

## User data and privacy

- User accounts and chat history are stored locally in `user_data.json`.
- Keep this file private. Do not commit real user accounts, passwords, email addresses, or chat histories to a public repository.
- Back up `user_data.json` before replacing or modifying the application.
- The current code retains SHA-256 password hashing for compatibility with existing accounts. **Plain SHA-256 is not an appropriate password-storage scheme for a production application.** Use a password-specific hashing algorithm such as Argon2id or bcrypt before deploying this for real users.
- This project is intended as a local learning/demo application, not a hardened multi-user production service.

## Troubleshooting

### No Ollama models appear

Run:

```bash
ollama list
```

If the list is empty, download a model, for example:

```bash
ollama pull qwen3
```

Then refresh the app.

### Cannot connect to Ollama

- Make sure the Ollama desktop app or service is running.
- Try `ollama list` in a terminal.
- Restart Ollama and then restart Streamlit.

### Python cannot import `streamlit` or `ollama`

Activate your virtual environment and run:

```bash
pip install -r requirements.txt
```

Or install the packages directly:

```bash
pip install streamlit ollama
```

### Existing account or chat history is missing

Make sure the app is running from the directory that contains your existing `user_data.json`. Back up this file before changing project files.

## Contributing

Contributions, bug reports, and UI suggestions are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Commit your changes.
4. Push the branch to your fork.
5. Open a pull request.

## License

Add a license before allowing others to reuse or distribute this project. If you do not add one, the repository is not automatically open-source licensed.

## Acknowledgements

- [Streamlit](https://streamlit.io/)
- [Ollama](https://ollama.com/)
