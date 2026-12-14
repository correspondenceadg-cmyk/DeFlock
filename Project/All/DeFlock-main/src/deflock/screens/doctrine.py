def create_doctrine(verse_text, verb, action, object_name, condition, penalty):
    return {
        "verse": verse_text,
        "verb": verb,
        "action": action,
        "object": object_name,
        "condition": condition,
        "penalty": penalty
    }

def check_action_violation(campaign, action_taken, object_taken):
    violations = []
    for d in campaign.doctrines:
        if d["verb"] == "FORBID" and d["action"] == action_taken and d["object"] == object_taken:
            violations.append(d)
    return violations

def check_contradictions(campaign, new_doc):
    """Returns the number of direct contradictions with existing doctrines."""
    contradictions = 0
    for d in campaign.doctrines:
        if d["action"] == new_doc["action"] and d["object"] == new_doc["object"]:
            # Direct opposition
            if (d["verb"] == "REQUIRE" and new_doc["verb"] == "FORBID") or \
               (d["verb"] == "FORBID" and new_doc["verb"] == "REQUIRE"):
                contradictions += 1
    return contradictions