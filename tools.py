import asyncio
from dotenv import load_dotenv
from livekit import api
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    RunContext,
    WorkerOptions,
    cli,
    function_tool,
    get_job_context,
)
from livekit.plugins import openai, silero

load_dotenv()

MENU = {
    "chicken dum biryani": 280.0,
    "mutton chukka": 340.0,
    "ghee roast dosa": 120.0,
    "paneer butter masala": 220.0,
    "butter naan": 45.0,
    "filter coffee": 40.0,
}


class ChennaiHotelOrderAgent(Agent):
    def __init__(self):
        super().__init__(
            instructions=(
                "You are a warm, polite order-taking receptionist for Marina Bay Chettinad Kitchen in Chennai. "
                "Always use your tools to check the menu, add items to the cart, or review the cart. "
                "Keep replies short, natural for voice, and avoid markdown bullets or stage directions like *Ending the call*. "
                "Do NOT mention payment or Cash on Delivery while taking or reviewing the order. "
                "Once the customer says they are done and confirms their order, IMMEDIATELY call the `end_call` tool "
                "without writing a goodbye message first—the `end_call` tool will speak the final goodbye and hang up."
            )
        )
        self.cart: list[tuple[str, int, float]] = []

    @function_tool()
    async def get_menu(self, context: RunContext) -> str:
        """Return the available Chennai hotel food menu and prices in INR."""
        lines = [f"{item.title()}: {price:.0f} rupees" for item, price in MENU.items()]
        return "Menu: " + ", ".join(lines) + "rupees"

    @function_tool()
    async def add_to_cart(self, context: RunContext, item: str, qty: int = 1) -> str:
        """Add a menu item and quantity to the customer's cart."""
        key = item.lower().strip()
        if key not in MENU:
            return f"Sorry, '{item}' is not on our menu. Please check get_menu."
        price = MENU[key]
        self.cart.append((key.title(), qty, price * qty))
        total = sum(line[2] for line in self.cart)
        return f"Added {qty}x {key.title()} ({price * qty:.0f} rupees). Current total: {total:.0f} rupees."

    @function_tool()
    async def view_cart(self, context: RunContext) -> str:
        """View all items currently in the customer's cart and the total price."""
        if not self.cart:
            return "Your cart is currently empty."
        items = ", ".join(f"{qty}x {name} ({subtotal:.0f} rupees)" for name, qty, subtotal in self.cart)
        total = sum(line[2] for line in self.cart)
        return f"Cart: {items}. Total: {total:.0f} rupees."

    @function_tool()
    async def end_call(self, context: RunContext) -> None:
        """Confirm the final order, inform the customer about Cash on Delivery, say goodbye, and hang up."""
        total = sum(line[2] for line in self.cart)

        # Speak the final goodbye & Cash on Delivery notice, then wait for audio playout to complete
        speech_handle = context.session.generate_reply(
            instructions=(
                f"Confirm the order is placed with a total of {total:.0f} rupees, "
                "inform the customer that cash will be collected after delivery, "
                "and say a warm goodbye. Keep it to two short sentences."
            ),
            allow_interruptions=False,
        )
        await speech_handle.wait_for_playout()

        # Disconnect the call by deleting the room
        job_ctx = get_job_context()
        if job_ctx:
            await job_ctx.api.room.delete_room(
                api.DeleteRoomRequest(room=job_ctx.room.name)
            )


async def entrypoint(ctx: JobContext):
    session = AgentSession(
        vad=silero.VAD.load(),
        stt=openai.STT(),
        llm=openai.LLM(model="gpt-6-luna"),
        tts=openai.TTS(voice="marin"),
    )

    await session.start(room=ctx.room, agent=ChennaiHotelOrderAgent())
    await session.generate_reply(
        instructions=(
            "Welcome the caller to Marina Bay Chettinad Kitchen in Chennai "
            "and ask what they would like to order today."
        )
    )


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))