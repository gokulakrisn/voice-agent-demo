from dotenv import load_dotenv
from livekit.agents import Agent, AgentSession, JobContext, WorkerOptions, cli
from livekit.plugins import openai, silero

load_dotenv()


async def entrypoint(ctx: JobContext):
    session = AgentSession(
        vad=silero.VAD.load(),
        stt=openai.STT(),
        llm=openai.LLM(model="gpt-6-luna"),
        tts=openai.TTS(voice="marin"),
    )

    await session.start(
        room=ctx.room,
        agent=Agent(
            instructions=(
                "You are a friendly, concise pizza shop cashier. "
                "Keep your responses short and natural for voice."
            )
        ),
    )

    await session.generate_reply(
        instructions="Greet the customer and ask what they would like to order today."
    )


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
