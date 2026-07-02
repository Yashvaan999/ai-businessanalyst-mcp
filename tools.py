from mcp.server.fastmcp import FastMCP
from pathlib import Path
import difflib

DATA_FOLDER = Path("data")

def register_tools(mcp):
    @mcp.tool()
    def list_files():
        """
        Return all requirement documents.
        """
        return [f.name for f in DATA_FOLDER.iterdir() if f.is_file()]


    @mcp.tool()
    def read_file(filename: str):
        """
        Read the contents of a requirement document.
        """

        file_path = DATA_FOLDER / filename

        if not file_path.exists():
            return f"{filename} does not exist."

        return file_path.read_text()

    @mcp.tool()
    def compare_files(file1: str, file2: str):
        """
        Compare two requirement documents and return the differences.
        """

        path1 = DATA_FOLDER / file1
        path2 = DATA_FOLDER / file2

        if not path1.exists():
            return f"{file1} does not exist."

        if not path2.exists():
            return f"{file2} does not exist."

        text1 = path1.read_text().splitlines()
        text2 = path2.read_text().splitlines()

        diff = difflib.unified_diff(
            text1,
            text2,
            fromfile=file1,
            tofile=file2,
            lineterm=""
        )

        return "\n".join(diff)
        
    @mcp.tool()
    def search_requirements(keyword: str):
        
        """
        Search every requirement document for a keyword.
        """
        print(f"search_requirements() called with keyword = {keyword}")
        keyword = keyword.lower()

        results = []

        for file in DATA_FOLDER.glob("*.md"):

            content = file.read_text().splitlines()

            matches = []

            for line in content:

                if keyword in line.lower():

                    matches.append(line)

            if matches:

                results.append(
                    {
                        "file": file.name,
                        "matches": matches
                    }
                )
        
        if not results:
            return f"No requirements found containing '{keyword}'."
        
        return results