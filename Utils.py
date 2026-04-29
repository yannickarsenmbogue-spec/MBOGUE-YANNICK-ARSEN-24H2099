import re
from typing import Tuple

def is_valid_url(url: str) -> bool:

    return url.startswith(('http://', 'https://'))

def validate_and_normalize_url(url: str) -> Tuple[bool, str]:

    url = url.strip()
    if not url:
        return False, "URL vide"
    if not is_valid_url(url):

        normalized = "https://" + url
        if is_valid_url(normalized):
            return True, normalized
        return False,
    return True, url