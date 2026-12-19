SERVICES = [

    {
        "number": "01",
        "name": "Roof cleaning",
        "slug": "roof-cleaning",
        "category": "Roofs",
        "image": "roof-cleaning",

        "alt": "Residential roof tiles",

        "description": (
            "A fresh look for your home, "
            "starting from the top. Refresh your "
            "roof and remove unwanted build-up."
        ),

        "headline": "A fresh look from above.",

        "detail": (
            "Give your roof the attention it deserves. "
            "Our roof cleaning service helps refresh "
            "its appearance and remove unwanted moss "
            "and build-up, bringing a cleaner look "
            "to your property's exterior."
        ),

        "meta_title": (
            "Roof Cleaning Services | Jet & Rinse"
        ),

        "meta_description": (
            "Professional roof cleaning across "
            "Hertfordshire, Essex and London. "
            "Contact Jet & Rinse for a free quote."
        ),
    },

    {
        "number": "02",
        "name": "Driveways & patios",
        "slug": "driveway-patio-cleaning",
        "category": "Outdoor spaces",
        "image": "driveway-patio-cleaning",

        "alt": "Residential driveway and outdoor paving",

        "description": (
            "Make every arrival a better one. "
            "Bring your outdoor spaces back "
            "to a clean, welcoming finish."
        ),

        "headline": "A brighter welcome home.",

        "detail": (
            "Your driveway and patio deserve just "
            "as much care as the rest of your home. "
            "Refresh your outdoor spaces with a "
            "professional clean and enjoy a more "
            "welcoming exterior."
        ),

        "meta_title": (
            "Driveway & Patio Cleaning | Jet & Rinse"
        ),

        "meta_description": (
            "Professional driveway and patio cleaning "
            "in Hertfordshire, Essex and London. "
            "Request your free quote from Jet & Rinse."
        ),
    },

    {
        "number": "03",
        "name": "Render cleaning",
        "slug": "render-cleaning",
        "category": "Exterior walls",
        "image": "render-cleaning",

        "alt": "Rendered exterior walls of a property",

        "description": (
            "Brighter walls. Better kerb appeal. "
            "Refresh your property's exterior "
            "with a cleaner appearance."
        ),

        "headline": "Bring your walls back to life.",

        "detail": (
            "Discolouration and unwanted build-up "
            "can change the appearance of your "
            "property over time. Our render cleaning "
            "service helps restore a fresher, "
            "brighter exterior."
        ),

        "meta_title": (
            "Render Cleaning Services | Jet & Rinse"
        ),

        "meta_description": (
            "Refresh your exterior walls with "
            "professional render cleaning across "
            "Hertfordshire, Essex and London."
        ),
    },

    {
        "number": "04",
        "name": "Gutter cleaning",
        "slug": "gutter-cleaning",
        "category": "Gutters",
        "image": "gutter-cleaning",

        "alt": "Residential roofline and rainwater gutter",

        "description": (
            "Clear gutters. One less thing "
            "to worry about. Keep unwanted "
            "leaves and debris out of the way."
        ),

        "headline": "Keep things flowing.",

        "detail": (
            "Leaves and debris can prevent gutters "
            "from working as intended. Our gutter "
            "cleaning service helps keep them clear "
            "so rainwater can flow where it should."
        ),

        "meta_title": (
            "Gutter Cleaning Services | Jet & Rinse"
        ),

        "meta_description": (
            "Local gutter cleaning across Hertfordshire, "
            "Essex and London. Get a free, "
            "no-obligation quote from Jet & Rinse."
        ),
    },

]
# ==================================================
# SERVICE DETAIL BENEFITS
# ==================================================

SERVICE_BENEFITS = {

    "roof-cleaning": [

        {
            "title": "Remove unwanted build-up",
            "description": (
                "Address moss and accumulated dirt "
                "that can affect the appearance "
                "of your roof."
            ),
        },

        {
            "title": "Refresh your property's appearance",
            "description": (
                "Give your roof a cleaner, fresher "
                "look as part of your property's exterior."
            ),
        },

        {
            "title": "A property-focused approach",
            "description": (
                "Discuss your roof's condition and "
                "requirements before arranging the work."
            ),
        },

    ],

    "driveway-patio-cleaning": [

        {
            "title": "Refresh outdoor surfaces",
            "description": (
                "Address accumulated dirt and unwanted "
                "build-up across your driveway or patio."
            ),
        },

        {
            "title": "A more welcoming exterior",
            "description": (
                "Bring a cleaner appearance to the "
                "outdoor spaces you use every day."
            ),
        },

        {
            "title": "Cleaning tailored to your surface",
            "description": (
                "Tell us about your paving, surface "
                "condition and cleaning requirements."
            ),
        },

    ],

    "render-cleaning": [

        {
            "title": "Address exterior discolouration",
            "description": (
                "Refresh walls affected by unwanted "
                "marks and accumulated build-up."
            ),
        },

        {
            "title": "Improve kerb appeal",
            "description": (
                "Give the exterior of your property "
                "a brighter, cleaner appearance."
            ),
        },

        {
            "title": "Consider your wall finish",
            "description": (
                "Discuss the type and condition of "
                "your render before arranging cleaning."
            ),
        },

    ],

    "gutter-cleaning": [

        {
            "title": "Remove leaves and debris",
            "description": (
                "Clear unwanted material that may "
                "accumulate inside your gutters."
            ),
        },

        {
            "title": "Support rainwater drainage",
            "description": (
                "Help keep gutters clear so rainwater "
                "can flow as intended."
            ),
        },

        {
            "title": "Discuss your property's needs",
            "description": (
                "Tell us about your guttering and "
                "property access when requesting a quote."
            ),
        },

    ],

}


for service in SERVICES:

    service["benefits"] = SERVICE_BENEFITS.get(
        service["slug"],
        [],
    )