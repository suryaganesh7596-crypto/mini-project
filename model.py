import re

def check_phishing(url):
    score = 0

    if len(url) > 25:
        score += 1

    if "https" not in url:
        score += 1

    keywords = ["login","verify","bank","secure","account"]
    for word in keywords:
        if word in url:
            score += 1

    if re.match(r"(\d{1,3}\.){3}\d{1,3}", url):
        score += 1

    return "Phishing Website ⚠️" if score >= 2 else "Legitimate Website ✅"
