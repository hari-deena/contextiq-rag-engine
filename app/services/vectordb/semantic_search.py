def similarity_search(
    db,
    query: str,
    k: int = 3
):

    results = db.similarity_search(
        query=query,
        k=k
    )

    return results