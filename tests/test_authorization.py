from src.authorization import is_authorized
from src.permission_retrieval import filter_authorized_chunks


TEST_CHUNKS = [
    "CORPORATE AI INVESTMENT POLICY\nVersion: 1.0",
    "SECTION 1 — PURPOSE\nGeneral policy information.",
    "SECTION 2 — INVESTMENT THRESHOLDS\nFinancial approvals.",
    "SECTION 3 — SECURITY REQUIREMENTS\nSecurity reviews.",
    "SECTION 4 — BUSINESS CASE REQUIREMENTS\nInvestment analysis."
]


def test_engineer_cannot_access_financial_sections():

    assert is_authorized("SECTION 2", "engineer") is False
    assert is_authorized("SECTION 4", "engineer") is False


def test_program_manager_can_access_financial_sections():

    assert is_authorized("SECTION 2", "program_manager") is True
    assert is_authorized("SECTION 4", "program_manager") is True


def test_unknown_role_denied():

    assert is_authorized("SECTION 2", "unknown_role") is False


def test_unknown_section_denied():

    assert is_authorized("SECTION 99", "program_manager") is False


def test_engineer_retrieval_excludes_restricted_sections():

    authorized = filter_authorized_chunks(
        TEST_CHUNKS,
        "engineer"
    )

    assert len(authorized) == 2
    assert all("SECTION 2" not in chunk for chunk in authorized)
    assert all("SECTION 4" not in chunk for chunk in authorized)


def test_program_manager_retrieval_includes_financial_sections():

    authorized = filter_authorized_chunks(
        TEST_CHUNKS,
        "program_manager"
    )

    assert len(authorized) == 4
    assert any("SECTION 2" in chunk for chunk in authorized)
    assert any("SECTION 4" in chunk for chunk in authorized)


def test_unclassified_documents_denied():

    authorized = filter_authorized_chunks(
        TEST_CHUNKS,
        "program_manager"
    )

    assert all(
        not chunk.startswith("CORPORATE AI INVESTMENT POLICY")
        for chunk in authorized
    )
