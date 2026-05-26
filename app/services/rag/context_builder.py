def build_context(documents):

    context = "\n\n".join(
        [doc.page_content for doc in documents]
    )

    return context

