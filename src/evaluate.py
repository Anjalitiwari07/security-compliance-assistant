"""Retrieval evaluation on a hand built question set.

Each question lists acceptable control ids. Several controls can be
correct for one finding, which is true in real audit mapping. We report
precision at 5, hit rate at 1, hit rate at 3 and grounding pass rate.
"""
from assistant import answer, grounding_check
from controls_data import load_controls
from retriever import TfidfRetriever

QUESTIONS = [
    ("dormant user accounts not disabled and admin access not reviewed",
     {"NIST-AC-2", "CIS-5", "SOC2-CC6.1"}),
    ("no MFA on remote access for administrators",
     {"NIST-IA-5", "CIS-5", "OWASP-A07", "SOC2-CC6.1"}),
    ("SQL injection found in search API parameter",
     {"OWASP-A03"}),
    ("users can view other customer records by changing the id in URL",
     {"OWASP-A01", "NIST-AC-3"}),
    ("vulnerability scan not run this quarter patching delayed",
     {"NIST-RA-5", "CIS-7"}),
    ("backups exist but restore was never tested",
     {"NIST-CP-4", "CIS-11", "SOC2-A1.2"}),
    ("audit logs collected but nobody reviews alerts",
     {"NIST-AU-6", "CIS-8", "OWASP-A09", "SOC2-CC7.2"}),
    ("default credentials found on cloud storage configuration",
     {"OWASP-A05", "NIST-CM-6"}),
    ("outdated library with known CVE in production application",
     {"OWASP-A06", "CIS-7"}),
    ("sensitive data stored without encryption at rest",
     {"NIST-SC-28", "CIS-3", "OWASP-A02", "SOC2-C1.1"}),
    ("firewall rules allow traffic from internet to database segment",
     {"NIST-SC-7", "CIS-13", "SOC2-CC6.6"}),
    ("production change deployed without approval or testing",
     {"SOC2-CC8.1"}),
    ("unknown devices connected to office network not in inventory",
     {"CIS-1"}),
    ("endpoint antivirus agent missing on some laptops",
     {"CIS-10"}),
    ("incident response plan exists but tabletop exercise never done",
     {"NIST-IR-4", "SOC2-CC7.4"}),
    ("passwords stored in plain text in database",
     {"OWASP-A02", "NIST-IA-5"}),
    ("login page has no rate limiting credential stuffing risk",
     {"OWASP-A07"}),
    ("server fetches user supplied URL internal metadata exposed",
     {"OWASP-A10"}),
    ("confidential files shared with all employees no classification",
     {"SOC2-C1.1", "CIS-3"}),
    ("input validation missing duplicate records processed twice",
     {"SOC2-PI1.4", "OWASP-A03"}),
    # Harder ones. I tried to avoid the exact words from the controls.
    ("people who left the company months ago can still sign in",
     {"NIST-AC-2", "CIS-5", "SOC2-CC6.1"}),
    ("only a password protects the VPN, nothing extra for admins",
     {"NIST-IA-5", "CIS-5", "OWASP-A07", "SOC2-CC6.1"}),
    ("typing a quote in the search box breaks the database query",
     {"OWASP-A03"}),
    ("I can see someone else's invoice if I guess the number in the link",
     {"OWASP-A01", "NIST-AC-3"}),
    ("we have not checked our servers for known holes since last year",
     {"NIST-RA-5", "CIS-7"}),
    ("nobody knows if the backups actually work, we never tried",
     {"NIST-CP-4", "CIS-11", "SOC2-A1.2"}),
    ("the system records everything but no human ever looks at it",
     {"NIST-AU-6", "CIS-8", "OWASP-A09", "SOC2-CC7.2"}),
    ("the storage bucket still had the factory settings on it",
     {"OWASP-A05", "NIST-CM-6"}),
    ("we are running a two year old version of a library with public flaws",
     {"OWASP-A06", "CIS-7"}),
    ("customer data sits on disk readable by anyone with access",
     {"NIST-SC-28", "CIS-3", "OWASP-A02", "SOC2-C1.1"}),
    ("anyone on the internet can reach the database directly",
     {"NIST-SC-7", "CIS-13", "SOC2-CC6.6"}),
    ("code went live on Friday with no one signing off",
     {"SOC2-CC8.1"}),
    ("random laptops show up on the network and IT has no record",
     {"CIS-1"}),
    ("some machines have no protection against viruses at all",
     {"CIS-10"}),
    ("if we got hacked tomorrow nobody has practised what to do",
     {"NIST-IR-4", "SOC2-CC7.4"}),
    ("you can read user passwords straight from the table",
     {"OWASP-A02", "NIST-IA-5"}),
]

# These are outside the corpus. The right behaviour is a refusal.
REFUSAL_QUESTIONS = [
    "what is the best recipe for biryani",
    "how do I file my income tax return this year",
    "quantum banana spaceship",
    "who won the cricket match yesterday",
]


def load():
    docs = load_controls()
    return docs, TfidfRetriever(docs)


def main():
    docs, retriever = load()
    valid_ids = {d["id"] for d in docs}
    precisions, hit1, hit3, grounded = [], 0, 0, 0
    misses = []
    for question, acceptable in QUESTIONS:
        results = retriever.search(question, k=5)
        ids = [d["id"] for _, d in results]
        relevant = sum(1 for i in ids if i in acceptable)
        precisions.append(relevant / max(len(ids), 1))
        hit1 += bool(ids and ids[0] in acceptable)
        hit3 += bool(set(ids[:3]) & acceptable)
        if not (set(ids[:3]) & acceptable):
            misses.append(question)
        ans = answer(question, results)
        grounded += grounding_check(ans, valid_ids)
        print(f"Q: {question}\n   top3: {ids[:3]}  acceptable: {sorted(acceptable)}")
    refused = 0
    for question in REFUSAL_QUESTIONS:
        ans = answer(question, retriever.search(question, k=5))
        refused += not ans["grounded"]
        print(f"Q (should refuse): {question}\n   refused: {not ans['grounded']}")
    n = len(QUESTIONS)
    print("\nResults")
    print(f"Controls indexed: {len(docs)}")
    print(f"Questions: {n} plus {len(REFUSAL_QUESTIONS)} refusal cases")
    print(f"Precision at 5: {sum(precisions)/n:.3f}")
    print(f"Hit rate at 1: {hit1/n:.3f}")
    print(f"Hit rate at 3: {hit3/n:.3f}")
    print(f"Grounding pass rate: {grounded/n:.3f}")
    print(f"Refusal correct: {refused}/{len(REFUSAL_QUESTIONS)}")
    if misses:
        print("\nMissed in top 3:")
        for m in misses:
            print(" -", m)


if __name__ == "__main__":
    main()
