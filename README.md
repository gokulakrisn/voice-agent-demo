# Food Ordering Voice Agent (LiveKit + OpenAI)

A 2-step starter project for building a real-time voice agent with **LiveKit Agents**, **Silero VAD**, and **OpenAI (STT, LLM, TTS)**.

## 1. Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Fill in LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET, and OPENAI_API_KEY

python step1_basic.py download-files
```

## 2. Run Step 1 — Minimal Voice Agent

```bash
python step1_basic.py dev
```

Open [agents-playground.livekit.io](https://agents-playground.livekit.io), connect to your room, and try interrupting the agent mid-sentence!

## 3. Run Step 2 — Food Ordering with Tools

```bash
python step2_tools.py dev
```

Try saying:
- *"What's on the menu?"*
- *"I'll take 2 Margherita pizzas and a garlic bread."*
- *"What's in my cart?"*
