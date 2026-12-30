StudyNest Go AI — local setup
1. Install Python 3.9 or newer.
2. Set OPENAI_API_KEY to your OpenAI API key in the server environment. Never put it in index.html or commit it to Git.
   Windows PowerShell: $env:OPENAI_API_KEY="your-key"
   macOS/Linux: export OPENAI_API_KEY="your-key"
3. Run: python server.py
4. Open http://localhost:8000 (not the HTML file directly).
5. Optional: set OPENAI_MODEL to a model supported by your API account and web search. Default: gpt-6.3-astra.
API and web search usage may incur charges. This is a personal/development server, not a production public hosting setup. Add authentication, persistent distributed rate limiting and HTTPS before public deployment. General chat messages are sent to the AI provider; local note commands remain on your browser. Live API access was not tested in this build.
