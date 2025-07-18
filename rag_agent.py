from llama_stack_client import LlamaStackClient

client = LlamaStackClient(base_url="http://0.0.0.0:8321")

embed_lm = next(m for m in client.models.list() if m.model_type == "embedding")
embedding_model = embed_lm.identifier

