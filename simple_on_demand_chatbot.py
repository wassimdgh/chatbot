#!/usr/bin/env python3
"""
Simple On-Demand L-Mobile Chatbot with RAM-safe RAG
- Disk-persistent vector store (ChromaDB DuckDB+Parquet)
- Page-by-page PDF processing with small-batch embeddings
- Incremental indexing per doc_id
- Retrieval returns top-N chunks; only retrieved pages are loaded for images

Minimal local test:
1. python -m venv venv && venv\\Scripts\\pip install -r requirements.txt
2. uvicorn simple_on_demand_server:app --reload
3. POST to /index with {"pdf_path":"dataset/l-mobile.pdf","doc_id":"l-mobile.pdf"}
4. POST to /chat with {"query":"Explain figure 3"}

Requirements (ensure in requirements.txt):
- sentence-transformers
- chromadb
- PyMuPDF
- transformers (optional for BLIP)
- pillow (for BLIP)
- psutil (optional for memory logging)
"""

import os
import json
import re
import fitz  # PyMuPDF
from openai import OpenAI
from dotenv import load_dotenv
import logging
import uuid
from typing import Iterable, List, Dict, Any, Generator, Tuple
from dataclasses import dataclass

# Optional deps
try:
    import psutil  # type: ignore
except Exception:  # pragma: no cover
    psutil = None

try:
    from sentence_transformers import SentenceTransformer  # type: ignore
except Exception:
    SentenceTransformer = None  # type: ignore

try:
    import chromadb  # type: ignore
    from chromadb.utils import embedding_functions  # type: ignore
except Exception:
    chromadb = None  # type: ignore
    embedding_functions = None  # type: ignore

try:
    from transformers import BlipProcessor, BlipForConditionalGeneration  # type: ignore
    from PIL import Image  # type: ignore
except Exception:
    BlipProcessor = None  # type: ignore
    BlipForConditionalGeneration = None  # type: ignore
    Image = None  # type: ignore

# Load environment
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class RetrievalConfig:
    chunk_size: int = int(os.getenv("CHUNK_SIZE", 1000))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", 200))
    embedding_batch_size: int = int(os.getenv("EMBEDDING_BATCH_SIZE", 64))
    persist_directory: str = os.getenv("PERSIST_DIRECTORY", "vectorstore")
    collection_name: str = os.getenv("COLLECTION_NAME", "lm_documents")
    top_k: int = int(os.getenv("TOP_K", 5))
    images_root: str = os.getenv("IMAGES_DIR", "images")
    use_openai_vision: bool = os.getenv("USE_OPENAI_VISION", "false").lower() in ["1", "true", "yes"]
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")


class SimpleOnDemandChatbot:
    def __init__(self):
        """Initialize the simple on-demand chatbot"""
        self.client = OpenAI(
            api_key=os.getenv('OPENAI_API_KEY'),
            base_url=os.getenv('OPENAI_BASE_URL', 'https://openrouter.ai/api/v1')
        )
        
        # PDF file path
        self.pdf_path = "dataset/l-mobile.pdf"
        self.pdf_doc = None
        self.total_pages = 0
        
        # Cache for loaded pages
        self.page_cache = {}
        self.max_cache_size = 10  # Keep only last 10 pages in memory

        # RAG configuration
        self.config = RetrievalConfig()

        # Vector store (Chroma) init
        if chromadb is None:
            raise RuntimeError("chromadb is required. Please add it to requirements and install.")
        os.makedirs(self.config.persist_directory, exist_ok=True)
        self.vector_client = chromadb.PersistentClient(path=self.config.persist_directory)
        # We manage embeddings manually, so no embedding function is attached to the collection
        self.collection = self.vector_client.get_or_create_collection(name=self.config.collection_name)

        # Embedding model lazy init
        self._embedder = None

        # BLIP model lazy init
        self._blip_processor = None
        self._blip_model = None
        
        print("Simple On-Demand L-Mobile Chatbot initialized")
    
    def load_pdf_info(self):
        """Load basic PDF information without loading all content"""
        try:
            if not os.path.exists(self.pdf_path):
                print(f"❌ PDF not found: {self.pdf_path}")
                return False
            
            self.pdf_doc = fitz.open(self.pdf_path)
            self.total_pages = len(self.pdf_doc)
            print(f"✅ PDF loaded: {self.pdf_path} ({self.total_pages} pages)")
            return True
            
        except Exception as e:
            print(f"❌ Error loading PDF: {e}")
            return False
    
    def get_page_text(self, page_number):
        """Get text from a specific page (with caching)"""
        if page_number in self.page_cache:
            return self.page_cache[page_number]
        
        try:
            if not self.pdf_doc:
                return None
            
            page = self.pdf_doc[page_number - 1]
            text = page.get_text()
            
            # Cache the result
            self.page_cache[page_number] = text
            
            # Manage cache size
            if len(self.page_cache) > self.max_cache_size:
                # Remove oldest entry
                oldest_key = min(self.page_cache.keys())
                del self.page_cache[oldest_key]
            
            return text
            
        except Exception as e:
            logger.error(f"Error getting text from page {page_number}: {e}")
            return None

    # ------------------------ RAG: Embeddings & Indexing ------------------------
    def _ensure_embedder(self):
        if self._embedder is None:
            if SentenceTransformer is None:
                raise RuntimeError("sentence-transformers is required. Please install it.")
            logger.info(f"Loading embedding model: {self.config.embedding_model}")
            self._embedder = SentenceTransformer(self.config.embedding_model)
        return self._embedder

    def embed_texts_batch(self, texts: Iterable[str]) -> List[List[float]]:
        """Embed a small batch of texts using a local sentence-transformers model."""
        embedder = self._ensure_embedder()
        texts_list = list(texts)
        if not texts_list:
            return []
        vectors = embedder.encode(
            texts_list,
            batch_size=min(len(texts_list), self.config.embedding_batch_size),
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        # Ensure Python lists
        return [v.tolist() if hasattr(v, 'tolist') else list(v) for v in vectors]

    def _chunk_text(self, text: str) -> List[Tuple[int, int, str]]:
        """Chunk text into overlapping windows. Returns list of (start, end, chunk_text)."""
        size = self.config.chunk_size
        overlap = self.config.chunk_overlap
        if len(text) <= size:
            return [(0, len(text), text)]
        chunks: List[Tuple[int, int, str]] = []
        start = 0
        while start < len(text):
            end = min(len(text), start + size)
            chunk = text[start:end]
            chunks.append((start, end, chunk))
            if end == len(text):
                break
            start = max(0, end - overlap)
        return chunks

    def _iter_pdf_chunks(self, pdf_path: str, doc_id: str) -> Generator[Tuple[str, str, Dict[str, Any]], None, None]:
        """
        Stream chunks from the PDF page by page without loading entire file.
        Yields (chunk_id, chunk_text, metadata).
        """
        pdf = fitz.open(pdf_path)
        try:
            for page_index in range(len(pdf)):
                page_number = page_index + 1
                page = pdf[page_index]
                text = page.get_text() or ""
                for local_idx, (start, end, chunk_text) in enumerate(self._chunk_text(text)):
                    chunk_id = f"{doc_id}__p{page_number}__c{local_idx}"
                    metadata = {
                        "doc_id": doc_id,
                        "page_number": page_number,
                        "chunk_local_index": local_idx,
                        "text_start": start,
                        "text_end": end,
                        "text_len": len(chunk_text),
                    }
                    yield (chunk_id, chunk_text, metadata)
        finally:
            pdf.close()

    def _existing_ids_for_doc(self, doc_id: str) -> set:
        """Fetch existing vector ids for a doc_id to support incremental indexing."""
        try:
            # Chroma get with where filter may page; assume small id list per doc
            result = self.collection.get(where={"doc_id": doc_id})
            existing = set(result.get("ids", []) or [])
            return existing
        except Exception as e:  # pragma: no cover
            logger.warning(f"Could not fetch existing ids for doc {doc_id}: {e}")
            return set()

    def _log_mem(self, note: str = ""):
        if psutil is None:
            return
        try:
            proc = psutil.Process(os.getpid())
            rss_mb = proc.memory_info().rss / (1024 * 1024)
            logger.info(f"RAM {rss_mb:.1f} MB {('- ' + note) if note else ''}")
        except Exception:
            pass

    def index_pdf_to_vectorstore(self, pdf_path: str, doc_id: str) -> Dict[str, Any]:
        """
        Index a single PDF into the persistent vector store in a RAM-safe way.
        - Page-by-page streaming
        - Small-batch embeddings
        - Incremental: skip chunks that already exist
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        os.makedirs(self.config.persist_directory, exist_ok=True)

        existing_ids = self._existing_ids_for_doc(doc_id)
        logger.info(f"Indexing doc_id={doc_id}. Existing chunks: {len(existing_ids)}")

        batch_ids: List[str] = []
        batch_texts: List[str] = []
        batch_metas: List[Dict[str, Any]] = []
        added_total = 0

        def flush_batch():
            nonlocal added_total
            if not batch_texts:
                return
            self._log_mem(f"Embedding batch size {len(batch_texts)}")
            vectors = self.embed_texts_batch(batch_texts)
            self.collection.add(ids=list(batch_ids), embeddings=vectors, documents=list(batch_texts), metadatas=list(batch_metas))
            added_total += len(batch_texts)
            batch_ids.clear()
            batch_texts.clear()
            batch_metas.clear()

        for chunk_id, chunk_text, meta in self._iter_pdf_chunks(pdf_path, doc_id):
            if chunk_id in existing_ids:
                continue
            batch_ids.append(chunk_id)
            batch_texts.append(chunk_text)
            batch_metas.append(meta)
            if len(batch_texts) >= self.config.embedding_batch_size:
                flush_batch()
        # flush remaining
        flush_batch()

        logger.info(f"Indexing complete for {doc_id}. Added chunks: {added_total}")
        # Persist is automatic for PersistentClient; but call to be safe if supported
        try:
            # some versions have no persist method; ignore if missing
            if hasattr(self.vector_client, "persist"):
                self.vector_client.persist()
        except Exception:
            pass
        return {"doc_id": doc_id, "added_chunks": added_total}

    # ------------------------ RAG: Retrieval ------------------------
    def search_vectors(self, query: str, top_k: int | None = None) -> List[Dict[str, Any]]:
        """Embed query and run vector similarity search across all docs."""
        k = top_k or self.config.top_k
        query_vec = self.embed_texts_batch([query])[0]
        result = self.collection.query(query_embeddings=[query_vec], n_results=k, include=["metadatas", "documents", "distances"])

        hits: List[Dict[str, Any]] = []
        ids = result.get("ids", [[]])[0]
        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]
        dists = result.get("distances", [[]])[0]

        for idx in range(len(ids)):
            distance = dists[idx] if idx < len(dists) else None
            score = None
            if distance is not None:
                # Convert cosine distance to similarity score in [0,1]
                try:
                    score = max(0.0, min(1.0, 1.0 - float(distance)))
                except Exception:
                    score = None
            hit = {
                "id": ids[idx],
                "text": docs[idx] if idx < len(docs) else "",
                "metadata": metas[idx] if idx < len(metas) else {},
            }
            if score is not None:
                hit["score"] = score
            hits.append(hit)
        return hits

    # ------------------------ Images & Captions ------------------------
    def extract_images_from_page(self, pdf_path: str, doc_id: str, page_number: int, max_images: int = 2) -> List[str]:
        """Extract up to max_images from a page and save under images/{doc_id}/... Return file paths."""
        out_dir = os.path.join(self.config.images_root, doc_id)
        os.makedirs(out_dir, exist_ok=True)

        doc = fitz.open(pdf_path)
        try:
            page = doc[page_number - 1]
            images = page.get_images(full=True)
            saved: List[str] = []
            for i, img in enumerate(images):
                if i >= max_images:
                    break
                xref = img[0]
                base = doc.extract_image(xref)
                img_bytes = base.get("image")
                ext = base.get("ext", "png")
                img_path = os.path.join(out_dir, f"page{page_number}_img{i+1}.{ext}")
                with open(img_path, "wb") as f:
                    f.write(img_bytes)
                saved.append(img_path)
            return saved
        finally:
            doc.close()

    def _ensure_blip(self):
        if self._blip_model is not None:
            return
        if BlipProcessor is None or BlipForConditionalGeneration is None or Image is None:
            raise RuntimeError("BLIP not available. Install transformers, pillow, and torch, or set USE_OPENAI_VISION=true.")
        logger.info("Loading BLIP captioning model (Salesforce/blip-image-captioning-base)...")
        self._blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
        self._blip_model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

    def caption_image(self, image_path: str) -> str:
        """Caption an image using local BLIP if available; optionally fallback to OpenAI Vision."""
        if not self.config.use_openai_vision:
            try:
                self._ensure_blip()
                assert self._blip_processor is not None and self._blip_model is not None and Image is not None
                image = Image.open(image_path).convert("RGB")
                inputs = self._blip_processor(images=image, return_tensors="pt")
                out = self._blip_model.generate(**inputs, max_new_tokens=40)
                caption = self._blip_processor.decode(out[0], skip_special_tokens=True)
                return caption
            except Exception as e:
                logger.warning(f"BLIP captioning failed, falling back to simple caption. Error: {e}")
                # fallthrough to OpenAI or simple
        # Fallback: try OpenAI Vision if enabled
        if self.config.use_openai_vision:
            try:
                import base64
                with open(image_path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("utf-8")
                prompt = "Provide a short, factual caption for this image."
                resp = self.client.chat.completions.create(
                    model="openai/gpt-4o-mini",
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {
                                    "type": "input_image",
                                    "image_url": f"data:image/png;base64,{b64}",
                                },
                            ],
                        }
                    ],
                    max_tokens=60,
                    temperature=0.2,
                )
                return resp.choices[0].message.content.strip()
            except Exception as e:  # pragma: no cover
                logger.warning(f"OpenAI Vision captioning failed: {e}")
        # Final fallback
        return "Image extracted from the document."

    def evaluate_image_relevance_with_llm(self, query: str, images_info: List[Dict[str, Any]], max_results: int = 3, answer_text: str | None = None) -> List[Dict[str, Any]]:
        """
        Use the LLM to score which images are most relevant to the user's query.
        Returns list of indices into images_info of selected images (ordered by relevance).
        If the LLM call fails or returns unparsable output, fall back to a simple keyword heuristic.
        """
        if not images_info:
            return []

        # Build compact prompt with each image's caption and a short page snippet
        entries = []
        for i, info in enumerate(images_info):
            caption = info.get("caption", "")
            filename = info.get("filename", os.path.basename(info.get("image_path", "")))
            snippet = info.get("page_snippet", "").replace('\n', ' ')[:300]
            entries.append(f"#{i}: filename: \"{filename}\"; caption: \"{caption}\"; page_snippet: \"{snippet}\"")

        prompt = (
            "You are an assistant that selects which images are relevant to a user's question about a document.\n"
            "Given the user query and a numbered list of images with a short caption and a short page snippet, return a JSON array of objects for the images you consider relevant.\n"
            "Each object must include: {\"index\": <image_index>, \"score\": <0.0-1.0>, \"reason\": <short reason>}\n"
            "Return only valid JSON. Do not include any other text.\n\n"
            f"User query: \"{query}\"\n\n"
            + (f"Assistant answer: \"{answer_text}\"\n\n" if answer_text else "")
            + "Images:\n"
            + "\n".join(entries)
            + "\n\nSelect up to " + str(max_results) + " images, ordered by relevance."
        )

        try:
            resp = self.client.chat.completions.create(
                model="openai/gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
                temperature=0.0,
            )
            raw = resp.choices[0].message.content.strip()
            # Try to parse JSON from the response
            try:
                parsed = json.loads(raw)
                # Expect a list of objects with 'index' and optional 'score' and 'reason'
                parsed_sorted = sorted(parsed, key=lambda x: float(x.get("score", 0.0)), reverse=True)
                results = []
                for p in parsed_sorted[:max_results]:
                    results.append({
                        "index": int(p.get("index")),
                        "score": float(p.get("score", 0.0)) if p.get("score") is not None else None,
                        "reason": str(p.get("reason", ""))
                    })
                return results
            except Exception:
                # Sometimes the model returns text with code fences or extra commentary
                # Try to extract the first JSON substring
                m = re.search(r"(\[\s*\{.*\}\s*\])", raw, re.S)
                if m:
                    try:
                        parsed = json.loads(m.group(1))
                        parsed_sorted = sorted(parsed, key=lambda x: float(x.get("score", 0.0)), reverse=True)
                        results = []
                        for p in parsed_sorted[:max_results]:
                            results.append({
                                "index": int(p.get("index")),
                                "score": float(p.get("score", 0.0)) if p.get("score") is not None else None,
                                "reason": str(p.get("reason", ""))
                            })
                        return results
                    except Exception:
                        pass
        except Exception as e:
            logger.warning(f"LLM image relevance evaluation failed: {e}")

        # Fallback heuristic: pick images whose caption, filename or page_snippet contains query/answer words
        aggregate_text = query + (" " + answer_text if answer_text else "")
        q_words = [w.lower() for w in re.findall(r"\w+", aggregate_text) if len(w) > 2]
        scored = []
        for i, info in enumerate(images_info):
            caption = info.get("caption", "").lower()
            snippet = info.get("page_snippet", "").lower()
            filename = info.get("filename", os.path.basename(info.get("image_path", ""))).lower()
            score = 0
            for w in q_words:
                # Strong match if filename contains the word (explicit naming)
                if w in filename:
                    score += 8
                # Caption matches are important
                if w in caption:
                    score += 4
                # Page snippet match contributes but less than caption
                if w in snippet:
                    score += 1
            # small boost for short exact phrase match
            if query.lower() in (caption + " " + snippet + " " + filename):
                score += 6
            if answer_text and answer_text.lower() in (caption + " " + snippet + " " + filename):
                score += 6
            # Boost for UI-related keywords when question/answer talks about interface
            ui_keywords = ['ui', 'interface', 'screenshot', 'dialog', 'menu', 'screen', 'layout', 'form', 'button']
            if any(k in aggregate_text.lower() for k in ui_keywords):
                for k in ui_keywords:
                    if k in caption or k in snippet or k in filename:
                        score += 3
            if score > 0:
                scored.append((score, i))

        if not scored:
            return []
        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for score, i in scored[:max_results]:
            results.append({
                "index": int(i),
                "score": float(score),
                "reason": "keyword match"
            })
        return results
    
    def search_pages(self, query, max_pages=5):
        """Search through pages to find relevant content with improved accuracy"""
        if not self.pdf_doc:
            return []
        
        # Enhanced query processing
        query_lower = query.lower()
        query_words = [word.strip().lower() for word in query.split() if len(word.strip()) > 2]
        
        # Add component-specific keywords
        component_keywords = ['component', 'editor', 'widget', 'form', 'field', 'input', 'button', 'panel', 'dialog', 'modal']
        if any(keyword in query_lower for keyword in component_keywords):
            query_words.extend(component_keywords)
        
        relevant_pages = []
        
        # Search through all pages for comprehensive coverage
        search_limit = self.total_pages
        
        for page_num in range(1, search_limit + 1):
            text = self.get_page_text(page_num)
            if not text:
                continue
            
            text_lower = text.lower()
            score = 0
            
            # Enhanced scoring system
            for word in query_words:
                if word in text_lower:
                    # Higher score for exact matches
                    score += text_lower.count(word) * 3
            
            # Exact phrase matching (highest priority)
            if query_lower in text_lower:
                score += 50
            
            # Component-specific scoring
            if any(keyword in query_lower for keyword in ['editor', 'component', 'widget']):
                if any(keyword in text_lower for keyword in ['editor', 'component', 'widget', 'form', 'field']):
                    score += 20
            
            # Visual content keywords (important for UI components)
            visual_keywords = ['diagram', 'figure', 'chart', 'image', 'screenshot', 'ui', 'interface', 'flowchart', 'architecture', 'layout', 'design']
            for keyword in visual_keywords:
                if keyword in text_lower:
                    score += 10
            
            # Example and usage keywords
            example_keywords = ['example', 'sample', 'instance', 'demonstration', 'illustration', 'usage', 'how to', 'implementation']
            for keyword in example_keywords:
                if keyword in text_lower:
                    score += 5
            
            # Address-specific keywords
            if 'address' in query_lower:
                address_keywords = ['address', 'phone', 'fax', 'email', 'website', 'communication', 'contact']
                for keyword in address_keywords:
                    if keyword in text_lower:
                        score += 15
            
            if score > 0:
                relevant_pages.append({
                    'page_number': page_num,
                    'text': text,
                    'score': score
                })
        
        # Sort by score and return top results
        relevant_pages.sort(key=lambda x: x['score'], reverse=True)
        return relevant_pages[:max_pages * 2]  # Return more pages for better coverage
    
    def chat(self, query):
        """Answer questions using vector retrieval; load only retrieved pages for images."""
        logger.info(f"Processing query: {query}")

        # Ensure basic PDF info for default pdf_path (used for images if doc matches default)
        if not self.pdf_doc:
            self.load_pdf_info()

        hits = self.search_vectors(query, top_k=self.config.top_k)
        used_fallback_pages = False
        fallback_pages: List[Dict[str, Any]] = []
        if not hits:
            # Fallback: do a lightweight PDF text search when vectorstore has no matches
            if not self.pdf_doc:
                self.load_pdf_info()
            fallback_pages = self.search_pages(query, max_pages=self.config.top_k)
            used_fallback_pages = len(fallback_pages) > 0
            if not used_fallback_pages:
                return {
                    "query": query,
                    "response": "No relevant context found. Try indexing your document via /index first.",
                    "sources": [],
                    "images": [],
                }

        # Build context and collect unique pages per doc for images
        context_parts: List[str] = []
        sources: List[Dict[str, Any]] = []
        pages_by_doc: Dict[str, set] = {}
        if used_fallback_pages:
            # Build context from simple page search results
            for p in fallback_pages:
                page_number = int(p.get("page_number", p.get("page", 1)))
                doc_id = os.path.basename(self.pdf_path)
                txt = p.get("text", "")
                score = float(p.get("score", 0.0))
                context_parts.append(f"[Doc: {doc_id} | Page {page_number}]\n{txt}\n")
                sources.append({
                    "doc_id": doc_id,
                    "page": page_number,
                    "page_number": page_number,
                    "chunk_id": None,
                    "score": round(score, 4),
                })
                pages_by_doc.setdefault(doc_id, set()).add(page_number)
        else:
            for h in hits:
                meta = h.get("metadata", {})
                doc_id = meta.get("doc_id", os.path.basename(self.pdf_path))
                page_number = int(meta.get("page_number", 1))
                chunk_id = h.get("id")
                score = float(h.get("score", 0.0))
                txt = h.get("text", "")
                context_parts.append(f"[Doc: {doc_id} | Page {page_number}]\n{txt}\n")
                sources.append({
                    "doc_id": doc_id,
                    # Keep both keys for compatibility with extension/UI
                    "page": page_number,
                    "page_number": page_number,
                    "chunk_id": chunk_id,
                    "score": round(score, 4),
                })
                pages_by_doc.setdefault(doc_id, set()).add(page_number)

        context = "\n\n".join(context_parts[: self.config.top_k])

        prompt = (
            "You are a helpful assistant answering questions about the provided PDF excerpts. "
            "Use ONLY the retrieved context below. Cite page numbers when relevant in the form (p X). "
            "If details are partial, provide the best concise summary from the context rather than refusing. "
            "Only say 'I do not have enough information' if the retrieved context is empty.\n\n"
            f"Retrieved context:\n{context}\n\nQuestion: {query}\n\nAnswer concisely:" 
        )

        try:
            response = self.client.chat.completions.create(
                model="openai/gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800,
                temperature=0.1,
            )
            answer = response.choices[0].message.content
        except Exception as e:
            logger.warning(f"LLM call failed, returning context snippet. Error: {e}")
            answer = f"Context-based summary (LLM unavailable):\n\n{context[:800]}..."

        # Extract candidate images and caption them, but defer selection to the LLM-based evaluator
        candidate_images: List[Dict[str, Any]] = []
        # Build absolute base URL for images so the extension can load them
        server_host = os.getenv("SERVER_HOST", "localhost")
        try:
            server_port = int(os.getenv("SERVER_PORT", 8000))
        except Exception:
            server_port = 8000
        base_url = f"http://{server_host}:{server_port}"
        for doc_id, pages in pages_by_doc.items():
            # Only handle default pdf for images unless the same path is supplied in index
            pdf_path = self.pdf_path if os.path.basename(self.pdf_path) == doc_id else os.path.join("dataset", doc_id)
            if not os.path.exists(pdf_path):
                continue
            for p in sorted(list(pages)):
                # Get a short page snippet to help image relevance decisions
                page_text = (self.get_page_text(p) or "").strip()
                page_snippet = page_text[:600]
                img_paths = self.extract_images_from_page(pdf_path, doc_id, p, max_images=4)
                for idx, ip in enumerate(img_paths):
                    caption = self.caption_image(ip)
                    # Normalize path and construct absolute URL served by FastAPI static mount
                    rel_path = ip.replace("\\", "/")
                    if rel_path.startswith("images/"):
                        url = f"{base_url}/{rel_path}"
                    else:
                        parts = rel_path.split("/images/")
                        url = f"{base_url}/images/{parts[-1]}" if len(parts) > 1 else f"{base_url}/images/{os.path.basename(rel_path)}"
                    candidate_images.append({
                        "page_number": p,
                        "page": p,
                        "image_path": ip,
                        "url": url,
                        "caption": caption,
                        "description": caption,
                        "page_snippet": page_snippet,
                        "filename": os.path.basename(ip),
                    })

        # Use LLM to evaluate which candidate images are most relevant to the query
        images: List[Dict[str, Any]] = []
        selected = self.evaluate_image_relevance_with_llm(
            query,
            candidate_images,
            max_results=3,
            answer_text=answer if isinstance(answer, str) else None,
        )
        # selected is a list of {index, score, reason}
        for sel in selected:
            i = int(sel.get("index", -1))
            if 0 <= i < len(candidate_images):
                item = dict(candidate_images[i])
                # attach evaluator metadata
                item["score"] = float(sel.get("score")) if sel.get("score") is not None else None
                item["reason"] = sel.get("reason", "")
                images.append(item)

        return {
            "query": query,
            "response": answer,
            "sources": sources,
            "images": images,
        }
    
    def get_status(self):
        """Get chatbot status"""
        return {
            'pdf_loaded': self.pdf_doc is not None,
            'total_pages': self.total_pages,
            'cached_pages': len(self.page_cache),
            'pdf_path': self.pdf_path,
            'vectorstore_dir': self.config.persist_directory,
            'collection': self.config.collection_name,
            'top_k': self.config.top_k
        }
    
    def close(self):
        """Close the PDF document"""
        if self.pdf_doc:
            self.pdf_doc.close()

def main():
    """Test the simple on-demand chatbot"""
    print("🤖 Simple On-Demand L-Mobile Chatbot Test")
    print("=" * 50)
    
    # Initialize chatbot
    chatbot = SimpleOnDemandChatbot()
    
    # Load PDF info
    if not chatbot.load_pdf_info():
        print("❌ Failed to load PDF")
        return False
    
    # Test questions
    test_questions = [
        "What is L-Mobile?",
        "How do I set up the development environment?",
        "What are the system requirements?"
    ]
    
    print("\n💬 Testing Questions...")
    
    for question in test_questions:
        print(f"\n{'='*40}")
        print(f"❓ Question: {question}")
        print('='*40)
        
        result = chatbot.chat(question)
        print(f"🤖 Answer: {result['response']}")
        
        if result['sources']:
            print(f"📚 Sources: Pages {[s['page_number'] for s in result['sources']]}")
    
    print("\n" + "=" * 50)
    print("🎉 Simple on-demand chatbot test completed!")
    print("\nThis chatbot:")
    print("✅ Loads pages only when needed")
    print("✅ Uses minimal memory")
    print("✅ Provides fast responses")
    print("✅ Caches recently used pages")
    
    chatbot.close()
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🚀 The simple on-demand chatbot is working!")
    else:
        print("\n❌ Test failed") 