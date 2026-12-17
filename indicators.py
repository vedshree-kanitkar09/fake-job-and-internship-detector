import re
RULES = [
    (r"registration fee|pay (a )?fee|security deposit|processing fee|training fee|pay to apply", "Asks for a registration or upfront fee"),
    (r"earn \$?\d+[\d,]* ?(per|a) (day|hour)|earn up to|unlimited (income|earning)|make money fast", "Unrealistic earning promises"),
    (r"no experience (needed|required)|anyone can (do|apply)", "No experience required for high pay"),
    (r"whatsapp|telegram", "Contact only via WhatsApp/Telegram"),
    (r"@gmail\.com|@yahoo\.com|@outlook\.com|@hotmail\.com", "Recruiter uses a free email address"),
    (r"urgent(ly)? hiring|immediate joining|limited seats|apply now!+|hurry", "Pressure / urgency language"),
    (r"bank (account|details)|aadhaar|pan card|ssn|social security", "Requests sensitive personal/bank details"),
    (r"work from home.*(daily|weekly) pay|data entry.*(daily|weekly)", "Generic work-from-home with quick pay"),
    (r"guaranteed (job|placement|income)|100% (job|placement)", "Guaranteed job or income claims"),
]
def find_indicators(text, company="", salary=""):
    t = f"{text} {salary}".lower()
    found = [msg for pat, msg in RULES if re.search(pat, t)]
    if not company.strip():
        found.append("Company name is missing")
    if len(text.split()) < 30:
        found.append("Job description is very short / vague")
    return found