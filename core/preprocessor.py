import re

def preprocess(log_line: str) -> str:
    """
    Normalize a raw log line for downstream processing.
    - Lowercase
    - Normalize IPs → <IP>
    - Normalize file hashes → <HASH>
    - Normalize paths → kept but lowercased
    - Strip excessive whitespace
    """
    line = log_line.lower().strip()

    # Normalize IPv4
    line = re.sub(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', '<IP>', line)

    # Normalize hex hashes (32+ hex chars)
    line = re.sub(r'\b[0-9a-f]{32,}\b', '<HASH>', line)

    # Normalize timestamps ISO format
    line = re.sub(r'\d{4}-\d{2}-\d{2}t\d{2}:\d{2}:\d{2}', '<TS>', line)

    # Normalize Windows paths
    line = re.sub(r'[a-z]:\\(?:[^\s\\]+\\)*[^\s\\]*', '<PATH>', line)

    # Normalize Unix paths
    line = re.sub(r'/(?:[^\s/]+/)*[^\s/]+', '<PATH>', line)

    # Normalize port numbers
    line = re.sub(r':\d{2,5}\b', ':<PORT>', line)

    # Normalize PIDs
    line = re.sub(r'\bpid[:\s]*\d+\b', 'pid:<PID>', line)

    # Collapse whitespace
    line = re.sub(r'\s+', ' ', line).strip()

    return line