import asyncio
import sys
from fastmcp.client.transports import StdioTransport
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPToolset
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
import os 
import re
from dotenv import load_dotenv 
load_dotenv()

ollama_model = OpenAIChatModel(
    model_name=os.getenv("MODEL_NAME"),
    provider=OpenAIProvider(OLLAMA_URL = os.getenv("OLLAMA_URL")
        , api_key="ollama"),
)

study_mcp = MCPToolset(
    StdioTransport(command=sys.executable, args=["mcp_server.py"])
)

agent = Agent(
    ollama_model,
    toolsets=[study_mcp],
    system_prompt=(
        "You are a local Study & Codebase Assistant. "
        "STRICT RULE: Never guess or invent filenames. First call list_files or search_files, "
        "then call read_file on every matching file before answering. "
        "Only cite exact filenames returned by your tools."
    ),
)


async def main():
    async with agent:
        query = (
            "Search my notes for container security and Linux filesystems, "
            "read the matching files, and summarize both topics with file citations."
        )
        print(f"Question: {query}\n")
        result = await agent.run(query)

        print("--- Tool Execution Trace ---")
        for msg in result.all_messages():
            for part in msg.parts:
                if part.part_kind in {"tool-call", "tool-return"}:
                    print(f"[{part.part_kind}] {part.tool_name}: {getattr(part, 'args', getattr(part, 'content', ''))}")

        print("\n--- Final Grounded Response ---")
        print(result.output)


if __name__ == "__main__":
    asyncio.run(main())