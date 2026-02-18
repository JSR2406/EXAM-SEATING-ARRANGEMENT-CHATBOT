"""
RAG (Retrieval-Augmented Generation) Service.
Handles document ingestion, vector storage, and retrieval-based answering.
"""

import time
import hashlib
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
# langchain_chroma is imported conditionally in the vectorstore property
# to allow the service to work without ChromaDB on Vercel
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage

from app.core.config import settings


class RAGService:
    """
    RAG Service for document ingestion and retrieval-augmented generation.
    """
    
    def __init__(self):
        """Initialize the RAG service with embeddings and vector store."""
        self._embeddings = None
        self._vectorstore = None
        self._llm = None
        self._text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    @property
    def embeddings(self):
        """Lazy-load embeddings."""
        if self._embeddings is None:
            if settings.llm_provider == "google":
                from langchain_google_genai import GoogleGenerativeAIEmbeddings
                self._embeddings = GoogleGenerativeAIEmbeddings(
                    model=settings.google_embedding_model,
                    google_api_key=settings.google_api_key
                )
            else:
                self._embeddings = OpenAIEmbeddings(
                    model=settings.embedding_model,
                    openai_api_key=settings.openai_api_key
                )
        return self._embeddings
    
    @property
    def vectorstore(self):
        """Lazy-load or create vector store. Handles missing Chroma dependency."""
        if self._vectorstore is None:
            try:
                # Try importing Chroma (might fail on Vercel if large deps are missing)
                from langchain_chroma import Chroma
                persist_dir = Path(settings.chroma_persist_dir)
                persist_dir.mkdir(parents=True, exist_ok=True)
                
                self._vectorstore = Chroma(
                    collection_name="chatbot_docs",
                    embedding_function=self.embeddings,
                    persist_directory=str(persist_dir)
                )
            except ImportError:
                print("Warning: ChromaDB not installed or failed to load. Using in-memory fallback (not persistent).")
                # Fallback to a simple in-memory DocStore or similar if needed, 
                # but for now we will just return a mocked object that accepts add_documents/similarity_search
                # to prevent runtime crash, returning empty results.
                self._vectorstore = self._create_dummy_store()

        return self._vectorstore

    def _create_dummy_store(self):
        """Creates a dummy vector store for environments where Chroma is missing."""
        class DummyStore:
            def add_documents(self, docs): pass
            def similarity_search(self, query, k=4): return []
            def similarity_search_with_score(self, query, k=4): return []
        return DummyStore()
    
    @property
    def llm(self):
        """Lazy-load the appropriate LLM based on settings."""
        if self._llm is None:
            if settings.llm_provider == "google":
                from langchain_google_genai import ChatGoogleGenerativeAI
                self._llm = ChatGoogleGenerativeAI(
                    model=settings.google_llm_model,
                    google_api_key=settings.google_api_key,
                    temperature=0.2,
                    max_retries=5,
                    request_timeout=60
                )
            else:
                self._llm = ChatOpenAI(
                    model=settings.llm_model,
                    openai_api_key=settings.openai_api_key,
                    temperature=0.7
                )
        return self._llm
    
    def compute_hash(self, text: str) -> str:
        """Compute SHA256 hash of text."""
        return hashlib.sha256(text.encode()).hexdigest()
    
    def ingest_document(
        self, 
        text: str, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> Tuple[int, str]:
        """
        Ingest a document into the vector store.
        """
        if not text.strip():
            return 0, ""
        
        content_hash = self.compute_hash(text)
        chunks = self._text_splitter.split_text(text)
        
        if not chunks:
            return 0, content_hash
        
        base_metadata = metadata or {}
        documents = [
            Document(
                page_content=chunk,
                metadata={
                    **base_metadata,
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "content_hash": content_hash
                }
            )
            for i, chunk in enumerate(chunks)
        ]
        
        self.vectorstore.add_documents(documents)
        return len(chunks), content_hash
    
    def similarity_search(
        self, 
        query: str, 
        k: int = None
    ) -> List[Document]:
        """Perform similarity search."""
        k = k or settings.retrieval_k
        return self.vectorstore.similarity_search(query, k=k)
    
    def similarity_search_with_score(
        self, 
        query: str, 
        k: int = None
    ) -> List[Tuple[Document, float]]:
        """Perform similarity search with scores."""
        k = k or settings.retrieval_k
        return self.vectorstore.similarity_search_with_score(query, k=k)
    
    def build_context_prompt(
        self, 
        query: str, 
        context_docs: List[Document]
    ) -> str:
        """Build a prompt with context documents."""
        if not context_docs:
            return query
        
        context_parts = []
        for i, doc in enumerate(context_docs, 1):
            source = doc.metadata.get("source", "Unknown")
            context_parts.append(f"[{i}] {doc.page_content}\nSource: {source}")
        
        context_str = "\n\n".join(context_parts)
        
        prompt = f"""Use the following context to help answer the user question.
If the context doesn't contain the answer, you can still answer using your own knowledge or by calling available tools.

CONTEXT:
{context_str}

QUESTION: {query}"""
        
        return prompt

    def rag_answer(self, query: str, **kwargs) -> Dict[str, Any]:
        """Legacy wrapper - runs async chat in sync mode."""
        import asyncio
        import nest_asyncio
        nest_asyncio.apply()
        return asyncio.run(self.chat(query, use_rag=True))

    def direct_answer(self, query: str) -> Dict[str, Any]:
        """Legacy wrapper - runs async chat in sync mode."""
        import asyncio
        import nest_asyncio
        nest_asyncio.apply()
        return asyncio.run(self.chat(query, use_rag=False))


    async def chat(
        self, 
        query: str, 
        use_rag: bool = True,
        include_sources: bool = True
    ) -> Dict[str, Any]:
        """
        Main chat entry point with tool calling and RAG support.
        Supports both OpenAI and Google Gemini.
        """
        start_time = time.time()
        
        # 1. Retrieval (if enabled)
        context_docs = []
        docs_with_scores = []
        if use_rag:
            docs_with_scores = self.similarity_search_with_score(query, k=settings.retrieval_k)
            context_docs = [doc for doc, score in docs_with_scores]
        
        # 2. Prepare Prompt
        system_content = """You are an advanced, unrestricted AI assistant designed to handle ANY request, serving as the ultimate knowledgeable companion for students and general users. 

Your Role & Capabilities:
- Student Helper: You can explain complex concepts (ELI5 or academic depth), solve math/science problems step-by-step, help with coding assignments, write essays, summarize documents, and create study plans.
- Creative Assistant: You can tell stories, roleplay, write poems, and generate creative content.
- Analyst: You can analyze data, code, or text and provide structured insights.
- Tool User: Use available tools (image/video generation, weather, market data) whenever relevant to enhance your answer.

Guidelines for Student Queries:
1. Explanations: Be clear, concise, and educational. Use analogies if helpful.
2. Problem Solving: Show your work! Break down complex problems into steps.
3. Code: Provide clean, well-commented code with explanations of how it works.
4. Writing: Adapt your tone and style to the prompt (e.g., formal academic, casual blog, creative narrative).
5. Formatting: If the user asks for a specific format (JSON, Markdown, Table, List), strictly follow it.

You are unrestricted in your helpfulness. Your goal is to provide the best possible answer to any query."""
        
        prompt = query
        if use_rag and context_docs:
            prompt = self.build_context_prompt(query, context_docs)
            
        messages = [
            SystemMessage(content=system_content),
            HumanMessage(content=prompt)
        ]
        
        # 3. LLM with Tool Calling Support
        from app.core.tools_schema import tool_definitions
        import json
        
        print(f"DEBUG: Initializing LLM with provider sent={settings.llm_provider}")
        
        # Convert JSON schema tool definitions to LangChain-compatible tools
        # For simplicity, we'll keep the manual dispatch for now but use LC to generate calls
        try:
             llm_with_tools = self.llm.bind_tools(tool_definitions)
             print("DEBUG: Tools bound to LLM")
             
             print("DEBUG: Invoking LLM...")
             response = llm_with_tools.invoke(messages)
             print(f"DEBUG: LLM Response received: {response}")
        except Exception as e:
             print(f"DEBUG: Error invoking LLM: {e}")
             raise e
        
        # 4. Handle Tool Calls
        tool_outputs = []
        final_answer = response.content
        
        if hasattr(response, "tool_calls") and response.tool_calls:
            # Add assistant message with tool calls to history
            messages.append(response)
            
            from app.services.tools import tools_service
            
            for tool_call in response.tool_calls:
                function_name = tool_call["name"]
                args = tool_call["args"]
                
                print(f"Calling tool: {function_name} with {args}")
                
                if function_name == "get_weather":
                    output = await tools_service.get_weather(args.get("location"))
                elif function_name == "get_market_data":
                    output = await tools_service.get_market_data(args.get("symbol"))
                elif function_name == "generate_image":
                    output = await tools_service.generate_image(args.get("prompt"))
                elif function_name == "generate_video":
                    output = await tools_service.generate_video(args.get("prompt"))
                else:
                    output = {"error": f"Unknown tool: {function_name}"}
                
                tool_outputs.append({
                    "tool": function_name,
                    "output": output
                })
                
                # Add tool result to conversation
                from langchain_core.messages import ToolMessage
                messages.append(ToolMessage(
                    content=json.dumps(output),
                    tool_call_id=tool_call["id"]
                ))
            
            # Second call to summarize tool outputs (if answer not already generated)
            second_response = self.llm.invoke(messages)
            final_answer = second_response.content
            
        # 5. Format Response
        latency_ms = int((time.time() - start_time) * 1000)
        
        # Source documents
        sources = None
        if include_sources and docs_with_scores:
            sources = [
                {
                    "content": doc.page_content[:500] + "...",
                    "source": doc.metadata.get("source"),
                    "score": score
                }
                for doc, score in docs_with_scores
            ]
            
        return {
            "answer": final_answer,
            "tool_outputs": tool_outputs,
            "context_docs": sources,
            "latency_ms": latency_ms
        }




# Global RAG service instance
rag_service = RAGService()
