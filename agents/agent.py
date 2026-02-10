import os
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents import Agent

# Set the Ollama API base
os.environ["OLLAMA_API_BASE"] = "http://localhost:11434"

# Define some example tools
def roll_die(sides: int = 6) -> int:
    """Roll a die with the specified number of sides.
    
    Args:
        sides: Number of sides on the die (default: 6)
    
    Returns:
        The result of the die roll
    """
    import random
    return random.randint(1, sides)

def check_prime(number: int) -> bool:
    """Check if a number is prime.
    
    Args:
        number: The number to check
    
    Returns:
        True if the number is prime, False otherwise
    """
    if number < 2:
        return False
    for i in range(2, int(number ** 0.5) + 1):
        if number % i == 0:
            return False
    return True

# Create the agent with functiongemma model
agent = Agent(
    model=LiteLlm(model="ollama_chat/functiongemma:latest"),
    name="dice_agent",
    description="Agent that can roll dice and check prime numbers",
    instruction="""
    You roll dice and answer questions about the outcome of the dice rolls.
    You can also check if numbers are prime.
    """,
    tools=[
        roll_die,
        check_prime,
    ],
)

# Export the agent
root_agent = agent
