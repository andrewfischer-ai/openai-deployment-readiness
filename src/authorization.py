DOCUMENT_PERMISSIONS = {
    "SECTION 1": ["engineer", "program_manager"],
    "SECTION 2": ["program_manager"],
    "SECTION 3": ["engineer", "program_manager"],
    "SECTION 4": ["program_manager"]
}


def is_authorized(section, user_role):

    allowed_roles = DOCUMENT_PERMISSIONS.get(section, [])

    return user_role in allowed_roles
    
