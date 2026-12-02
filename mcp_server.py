from pathlib import Path
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("StudyAssistantMCP")
BASE_DIR = Path("./knowledge_base").resolve()


@mcp.tool()
def list_files() -> list[str]:
    """List all available files inside the knowledge base."""
    files = [
        p.relative_to(BASE_DIR).as_posix()
        for p in BASE_DIR.rglob("*")
        if p.is_file() and p.suffix in {".md", ".txt", ".py"}
    ]
    return files or ["Knowledge base is empty."]


@mcp.tool()
def search_files(query: str) -> list[str]:
    """Search filenames and file contents for any matching keyword in the query."""
    tokens = [t.lower() for t in query.split() if len(t) > 2]
    matches = []
    for path in BASE_DIR.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".txt", ".py"}:
            rel_path = path.relative_to(BASE_DIR).as_posix()
            haystack = f"{rel_path}\n{path.read_text(encoding='utf-8', errors='ignore')}".lower()
            if any(tok in haystack for tok in tokens):
                matches.append(rel_path)
    return matches or ["No matching files found."]


@mcp.tool()
def read_file(relative_path: str) -> str:
    """Read the full text content of a specific file inside the knowledge base."""
    target = (BASE_DIR / relative_path).resolve()

    if not target.is_relative_to(BASE_DIR):
        return "Access denied: path escapes knowledge_base directory."
    if not target.is_file():
        return f"File not found: {relative_path}"

    return target.read_text(encoding="utf-8", errors="ignore")


if __name__ == "__main__":
    mcp.run()