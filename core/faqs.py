# ==================================================
# JET & RINSE
# Dynamic Frequently Asked Questions
# ==================================================


def get_faqs(business):

    phone = business["phone"]

    email = business["email"]

    whatsapp_available = bool(
        business["whatsapp_url"]
    )

    quote_answer = (
        "Simply complete our online quote form"
    )

    if whatsapp_available:

        quote_answer += (
            " or send us a few photos on WhatsApp"
        )

    quote_answer += (
        ". We'll review your requirements and "
        "get in touch to discuss your quote."
    )

    photo_answer = (
        "Photographs are optional, but they help us "
        "understand your property and the work involved. "
        "You can upload them through our quote form"
    )

    if whatsapp_available:

        photo_answer += (
            " or send them on WhatsApp"
        )

    photo_answer += "."

    contact_answer = f"Call us on {phone}"

    if whatsapp_available:

        contact_answer += ", message us on WhatsApp"

    contact_answer += (
        f" or email {email}. "
        "We're happy to discuss your requirements."
    )

    return [

        {
            "question": "How do I get a free quote?",
            "answer": quote_answer,
        },

        {
            "question": "Which areas do you cover?",
            "answer": (
                "We provide exterior cleaning across "
                "Hertfordshire, Essex and London. "
                "If you're unsure whether we cover "
                "your address, simply send us your postcode."
            ),
        },

        {
            "question": "What types of cleaning do you offer?",
            "answer": (
                "We offer roof cleaning, driveway and patio "
                "cleaning, render cleaning and gutter cleaning. "
                "Whether it's one area or several, we're happy "
                "to discuss your requirements."
            ),
        },

        {
            "question": "Can I request more than one service?",
            "answer": (
                "Absolutely. Select Multiple services on our "
                "quote form and tell us which areas of your "
                "property need attention."
            ),
        },

        {
            "question": "Do I need to provide photographs?",
            "answer": photo_answer,
        },

        {
            "question": "How much will exterior cleaning cost?",
            "answer": (
                "Every property is different. We'll provide "
                "a quote based on your requirements rather "
                "than using a one-size-fits-all price. "
                "Get in touch for a free, no-obligation quote."
            ),
        },

        {
            "question": "How do I arrange a cleaning appointment?",
            "answer": (
                "Once you're happy with your quote, "
                "we'll discuss a suitable date and the "
                "arrangements for your clean."
            ),
        },

        {
            "question": "How can I contact Jet & Rinse?",
            "answer": contact_answer,
        },

    ]