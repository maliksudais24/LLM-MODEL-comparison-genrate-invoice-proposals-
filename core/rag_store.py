import os, json, pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class RAGStore:
    def __init__(self, data_dir, store_path):
        self.data_dir = data_dir
        self.store_path = store_path
        self.vectorizer = None
        self.matrix = None
        self.chunks = []

    def _load_catalog_chunks(self):
        catalog_path = os.path.join(self.data_dir, "service_catalog.json")
        chunks = []
        with open(catalog_path, "r") as f:
            catalog = json.load(f)
        for item in catalog:
            text = f"{item['name']} ({item.get('domain','General')}): {item['description']} (standard rate: {item['standard_rate']} per {item['unit']})"
            chunks.append({"text": text, "source": f"catalog:{item['id']}"})
        return chunks

    def _load_past_document_chunks(self):
        docs_dir = os.path.join(self.data_dir, "past_documents")
        chunks = []
        for filename in os.listdir(docs_dir):
            if not filename.endswith(".txt"):
                continue
            with open(os.path.join(docs_dir, filename), "r") as f:
                content = f.read()
            for para in content.split("\n\n"):
                para = para.strip()
                if len(para) > 20:
                    chunks.append({"text": para, "source": f"past_doc:{filename}"})
        return chunks

    def build_index(self):
        self.chunks = self._load_catalog_chunks() + self._load_past_document_chunks()
        texts = [c["text"] for c in self.chunks]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(texts)
        os.makedirs(os.path.dirname(self.store_path), exist_ok=True)
        with open(self.store_path, "wb") as f:
            pickle.dump({"vectorizer": self.vectorizer, "matrix": self.matrix, "chunks": self.chunks}, f)
        print(f"[rag_store] Indexed {len(self.chunks)} chunks -> {self.store_path}")

    def load(self):
        with open(self.store_path, "rb") as f:
            data = pickle.load(f)
        self.vectorizer = data["vectorizer"]
        self.matrix = data["matrix"]
        self.chunks = data["chunks"]

    def search(self, query, top_k=3, min_score=0.05):
        if self.vectorizer is None:
            self.load()
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.matrix)[0]
        ranked = sorted(zip(scores, self.chunks), key=lambda x: x[0], reverse=True)
        return [{"text": c["text"], "source": c["source"], "score": round(float(s), 3)}
                for s, c in ranked[:top_k] if s >= min_score]
