import asyncio
from dotenv import load_dotenv
from agents import Agent, Runner
from agents.mcp import MCPServerStdio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prompts import USER_STORY_PROMPT
load_dotenv()


async def main():

    async with MCPServerStdio(
    params={
        "command": "python",
        "args": ["server.py"],
    }
    ) as mcp_server:

        agent = Agent(
        name="Requirement Analyst",
        instructions=f"""
        You are a Senior Business Analyst.

        {USER_STORY_PROMPT}

        Rules:

        - Always use MCP tools to retrieve information.
        - Never guess document contents.
        - Use list_files(), read_file(), compare_files(), and search_requirements() whenever appropriate.
        - You may use multiple tools before answering.
        - After gathering information, produce business-quality outputs such as summaries, user stories, acceptance criteria, and test cases.
        """,
            mcp_servers=[mcp_server],
        )

        while True:
            query = input("\nYou: ")

            if query.lower() == "exit":
                break

            result = await Runner.run(agent, query)

            print("\n===== RESULT =====")
            print(result)

            print("\n===== FINAL OUTPUT =====")
            print(result.final_output)


asyncio.run(main())