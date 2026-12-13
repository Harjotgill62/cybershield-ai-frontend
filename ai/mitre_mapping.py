
MITRE = {
    "BRUTE_FORCE": [{
        "technique_id": "T1110",
        "name": "Brute Force",
        "tactic": "Credential Access",
        "description": "Repeated attempts to guess credentials.",
        "reference": "https://attack.mitre.org/techniques/T1110/"
    }],

    "PORT_SCAN": [{
        "technique_id": "T1046",
        "name": "Network Service Discovery",
        "tactic": "Discovery",
        "description": "Discovery of services running on remote hosts.",
        "reference": "https://attack.mitre.org/techniques/T1046/"
    }],

    "DOS": [{
        "technique_id": "T1498",
        "name": "Network Denial of Service",
        "tactic": "Impact",
        "description": "Adversary activity intended to deny network availability.",
        "reference": "https://attack.mitre.org/techniques/T1498/"
    }],

    "DATA_EXFILTRATION": [{
        "technique_id": "T1041",
        "name": "Exfiltration Over C2 Channel",
        "tactic": "Exfiltration",
        "description": "Exfiltration over an established command-and-control channel; this mapping requires supporting C2 evidence.",
        "reference": "https://attack.mitre.org/techniques/T1041/"
    }],

    "SUSPICIOUS_LOGIN": [{
        "technique_id": "T1078",
        "name": "Valid Accounts",
        "tactic": "Initial Access",
        "description": "Potential misuse of legitimate accounts, requiring analyst validation.",
        "reference": "https://attack.mitre.org/techniques/T1078/"
    }]
}


def map_techniques(predicted_class: str):
    return MITRE.get(str(predicted_class).upper(), [])
