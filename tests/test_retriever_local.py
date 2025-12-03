from app.rag.retriever_opensearch import retrieve_context


def test_retrieve_context_returns_stub_results_in_local():
    results = retrieve_context("test question", filters={"jurisdiction": "EU"})
    assert results
    assert results[0].title
