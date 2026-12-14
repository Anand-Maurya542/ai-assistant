from fastmcp import FastMCP
import logging
from rag import search


mcp = FastMCP("Knowledge Base Server")
logger = logging.getLogger(__name__)


@mcp.tool()
def search_knowledge_base(query):
    """Searches the knowledge base for relevant information based on the provided query. 
    Returns the most relevant information from the knowledge base."""
    results = search(query, top_k=2)
    logger.info(f"🔧 search_knowledge_base({query})")

    for r in results:
        logger.info(f"  ↳ {r['score']:.4f} - {r['source']} #{r['chunk_id']}...")

    blocks = []
    for r in results:
        fileName = r['source']
        chunk_id = r['chunk_id']
        text = r['text']

        header = f"Source: {fileName} | Chunk ID: {chunk_id}"
        block = f"{header}\n{text}"
        blocks.append(block)
            

    return "\n\n".join(blocks)

mcp.run(show_banner=False)