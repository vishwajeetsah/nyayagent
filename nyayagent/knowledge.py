"""Document checklists and DLSA next-steps per category."""
DOCUMENT_CHECKLISTS = {
    "family": ["Aadhaar card", "Marriage certificate / wedding photos & invitation",
               "Children's birth certificates (if custody/maintenance)",
               "Income proof of both spouses (if available)", "Any prior court orders"],
    "labour": ["Aadhaar card", "Appointment letter / ID card / attendance record",
               "Payslips or bank statements showing salary", "PF/ESI number if any",
               "Termination letter (if issued)"],
    "consumer": ["Aadhaar card", "Bill / invoice / booking receipt",
                 "Warranty card (if any)", "Complaint emails/messages with the seller",
                 "Photos of defective product/service"],
    "criminal": ["Aadhaar card", "FIR copy (if registered)", "Arrest memo / remand papers (if in custody)",
                 "Medical report (if injured)", "Any notices or warrants received"],
    "land_property": ["Aadhaar card", "Sale deed / registry papers", "Khatauni / khasra / revenue records",
                      "Property tax receipts", "Photos of encroachment/dispute site"],
    "women_child": ["Aadhaar card", "Medical report (if violence/injury)", "Marriage proof (if applicable)",
                    "Children's documents", "Any prior complaints to police/helpline"],
    "senior_citizen": ["Aadhaar card", "Age proof / pension documents", "Property documents (if dispute)",
                       "Medical records (if maintenance for treatment)", "Bank passbook"],
    "disability": ["Aadhaar card", "Disability certificate / UDID card", "Medical records",
                   "Income certificate (if claiming pension/benefits)", "Rejection letters (if any)"],
    "disaster_atrocity": ["Aadhaar card", "Caste certificate (for atrocity matters)",
                          "Photos of damage/loss", "Relief camp / survey records",
                          "FIR copy (if registered)", "Bank passbook for compensation DBT"],
    "general_civil": ["Aadhaar card", "Agreement / promissory note / cheque (as applicable)",
                      "Legal notices exchanged", "Supporting receipts or correspondence"],
}

NEXT_STEPS = [
    "Visit the District Legal Services Authority (DLSA) front office / Legal Aid Clinic at the district court premises with the documents above.",
    "Fill the free legal aid application form; the DLSA verifies Section 12 eligibility.",
    "On approval, a panel advocate is assigned at no cost; note the advocate's name and next date.",
    "Attend every hearing/date given; carry originals plus one photocopy set.",
    "If the matter can settle, ask the DLSA about mediation / Lok Adalat — faster and free.",
]


def document_checklist(category: str) -> list[str]:
    # Return a copy: callers may annotate/trim the list for one citizen,
    # and that must not mutate the shared checklist for everyone after.
    return list(DOCUMENT_CHECKLISTS.get(
        category, DOCUMENT_CHECKLISTS["general_civil"]))


def next_steps(category: str) -> list[str]:
    return list(NEXT_STEPS)
