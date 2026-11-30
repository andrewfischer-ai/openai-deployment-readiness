from src.authorization import is_authorized
from src.document_loader import load_document, split_into_sections
from src.hybrid_search import hybrid_search


def get_section_name(chunk):
    """Extract the section identifier from a document chunk."""

    first_line = chunk.strip().split("\n")[0]

    if first_line.startswith("SECTION "):
        return " ".join(first_line.split()[:2])

    return None


def filter_authorized_chunks(chunks, user_role):
    """Return only documents the user's role can access."""

    authorized_chunks = []

    for chunk in chunks:

        section = get_section_name(chunk)

        if section and is_authorized(section, user_role):
            authorized_chunks.append(chunk)

    return authorized_chunks


if __name__ == "__main__":

    document = load_document("ai_investment_policy.txt")
    chunks = split_into_sections(document)

    user_role = "program_manager"

    question = "Who approves AI investments exceeding $100,000?"

    authorized_chunks = filter_authorized_chunks(
        chunks,
        user_role
    )

    print(f"\nUser role: {user_role}")
    print(f"Total document chunks: {len(chunks)}")
    print(f"Authorized chunks: {len(authorized_chunks)}")

    results = hybrid_search(
        question,
        authorized_chunks,
        top_k=3
    )

    print("\nRETRIEVAL RESULTS")
    print("-----------------")

    for result in results:
        print(result["content"][:250])
