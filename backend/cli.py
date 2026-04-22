import os
from dotenv import load_dotenv

load_dotenv()

from agent.graph import agent_graph
from agent.state import create_initial_state


def main():
    state = create_initial_state()

    print("╔═══════════════════════════════════════════════╗")
    print("║    🤖  AutoStream AI Agent — CLI Mode         ║")
    print("╠═══════════════════════════════════════════════╣")
    print("║  Ask about pricing, features, or sign up!     ║")
    print("║  Type 'quit' or 'exit' to stop.               ║")
    print("╚═══════════════════════════════════════════════╝\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye! 👋")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye! 👋")
            break

        state["user_message"] = user_input
        state["response"] = ""

        result = agent_graph.invoke(state)

        response = result.get("response", "Sorry, I couldn't process that.")
        print(f"\nAgent: {response}\n")

        state = {
            "messages": result.get("messages", []),
            "user_message": "",
            "intent": result.get("intent", ""),
            "lead_info": result.get("lead_info", state.get("lead_info", {})),
            "response": "",
            "collecting_lead": result.get("collecting_lead", False),
            "lead_captured": result.get("lead_captured", False),
        }


if __name__ == "__main__":
    main()
