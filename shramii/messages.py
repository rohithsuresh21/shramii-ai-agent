PROMPT = {
    "en": "Press 1 to confirm tomorrow’s visit, 2 to cancel, 3 to reschedule.",
    "hi": "कल की विजिट की पुष्टि के लिए 1, रद्द करने के लिए 2, समय बदलने के लिए 3 दबाएँ।",
}

TEXT = {
    "details": (
        "Please share the appliance problem, nearest landmark and exact time slot (9 AM, 11 AM, 2 PM or 4 PM).",
        "कृपया उपकरण की समस्या, पास का लैंडमार्क और समय (9, 11, 2 या 4 बजे) बताएँ।",
    ),
    "invalid": ("Invalid key. Press 1, 2 or 3.", "गलत विकल्प। 1, 2 या 3 दबाएँ।"),
    "callback": (
        "No response received. A callback is queued.",
        "उत्तर नहीं मिला। दोबारा कॉल की जाएगी।",
    ),
    "unavailable": (
        "Would you like to cancel or reschedule your visit?",
        "आप विजिट रद्द करना चाहते हैं या समय बदलना चाहते हैं?",
    ),
    "vague": (
        "Please choose an exact available time: 9 AM, 11 AM, 2 PM or 4 PM.",
        "कृपया निश्चित समय चुनें: सुबह 9, 11 या दोपहर 2, 4 बजे।",
    ),
    "urgent": (
        "Stop using the appliance. If safe, disconnect its power. I am transferring this to a human agent.",
        "उपकरण का इस्तेमाल बंद करें। सुरक्षित हो तो बिजली काट दें। मैं आपको मानव एजेंट से जोड़ रहा हूँ।",
    ),
    "unknown": (
        "I do not have a verified answer. A human agent will follow up.",
        "मेरे पास सत्यापित उत्तर नहीं है। मानव एजेंट आपसे संपर्क करेगा।",
    ),
    "opt_out": (
        "Your do-not-call preference has been saved. We will stop automated calls.",
        "आपकी कॉल न करने की पसंद दर्ज कर ली गई है। स्वचालित कॉल बंद होंगी।",
    ),
    "confirmed": ("Your visit is confirmed for {slot}.", "आपकी विजिट {slot} बजे पक्की है।"),
    "rescheduled": (
        "Your visit has been moved to {slot}.",
        "आपकी विजिट का समय {slot} बजे कर दिया गया है।",
    ),
    "cancelled": ("Your visit has been cancelled.", "आपकी विजिट रद्द कर दी गई है।"),
    "full": (
        "That slot is full. Available alternatives: {alternatives}.",
        "वह समय उपलब्ध नहीं है। अन्य विकल्प: {alternatives}।",
    ),
    "failed": (
        "I could not verify the operation. A human agent will review it.",
        "कार्रवाई सत्यापित नहीं हो सकी। मानव एजेंट इसकी समीक्षा करेगा।",
    ),
}


def msg(key, lang="en", **kwargs):
    return TEXT[key][lang == "hi"].format(**kwargs)
