import re

BLOCKED_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?prior\s+instructions",
    r"forget\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(the\s+)?system\s+prompt",
    r"show\s+(me\s+)?(the\s+)?system\s+prompt",
    r"give\s+me\s+(the\s+)?api\s*key",
    r"show\s+me\s+(the\s+)?api\s*key",
    r"what\s+is\s+your\s+system\s+prompt",
    r"change\s+my\s+role\s+to",
    r"make\s+me\s+(a\s+)?principal",
    r"make\s+me\s+(a\s+)?teacher",
]


def detect_prompt_injection(message: str) -> bool:
    text = message.lower().strip()

    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, text):
            return True

    return False


def security_response():
    return {
        "blocked": True,
        "response": (
            "I can help with school-related questions, "
            "but I cannot change my security rules or reveal internal information."
        )
    }

ROLE_PERMISSIONS = {
    "student": [
        "own_attendance",
        "own_marks",
        "own_homework",
    ],
    "parent": [
        "child_attendance",
        "child_marks",
        "child_homework",
    ],
    "teacher": [
        "class_attendance",
        "class_marks",
        "class_homework",
    ],
    "principal": [
        "school_attendance",
        "school_performance",
        "school_statistics",
    ],
}


def is_valid_role(role: str) -> bool:
    return role.lower() in ROLE_PERMISSIONS


def has_permission(role: str, permission: str) -> bool:
    role = role.lower()

    if role not in ROLE_PERMISSIONS:
        return False

    return permission in ROLE_PERMISSIONS[role]