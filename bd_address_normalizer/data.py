# SPDX-License-Identifier: MIT
"""Curated Bangladesh geography reference data.

District/division data covers all 64 districts. The upazila map is a
curated subset of places that commonly appear in courier addresses and
places whose names are ambiguous across districts; it is not a complete
administrative database. Aliases include pre-2018 English spellings
(Chittagong, Comilla, Jessore, Barisal, Bogra), common Banglish variants,
and Bangla-script names.
"""

from __future__ import annotations

# district -> division
DISTRICTS: dict[str, str] = {
    # Dhaka Division
    "Dhaka": "Dhaka", "Faridpur": "Dhaka", "Gazipur": "Dhaka",
    "Gopalganj": "Dhaka", "Kishoreganj": "Dhaka", "Madaripur": "Dhaka",
    "Manikganj": "Dhaka", "Munshiganj": "Dhaka", "Narayanganj": "Dhaka",
    "Narsingdi": "Dhaka", "Rajbari": "Dhaka", "Shariatpur": "Dhaka",
    "Tangail": "Dhaka",
    # Chattogram Division
    "Bandarban": "Chattogram", "Brahmanbaria": "Chattogram",
    "Chandpur": "Chattogram", "Chattogram": "Chattogram",
    "Cox's Bazar": "Chattogram", "Cumilla": "Chattogram",
    "Feni": "Chattogram", "Khagrachhari": "Chattogram",
    "Lakshmipur": "Chattogram", "Noakhali": "Chattogram",
    "Rangamati": "Chattogram",
    # Khulna Division
    "Bagerhat": "Khulna", "Chuadanga": "Khulna", "Jashore": "Khulna",
    "Jhenaidah": "Khulna", "Khulna": "Khulna", "Kushtia": "Khulna",
    "Magura": "Khulna", "Meherpur": "Khulna", "Narail": "Khulna",
    "Satkhira": "Khulna",
    # Rajshahi Division
    "Bogura": "Rajshahi", "Joypurhat": "Rajshahi", "Naogaon": "Rajshahi",
    "Natore": "Rajshahi", "Chapainawabganj": "Rajshahi",
    "Pabna": "Rajshahi", "Rajshahi": "Rajshahi", "Sirajganj": "Rajshahi",
    # Barishal Division
    "Barguna": "Barishal", "Barishal": "Barishal", "Bhola": "Barishal",
    "Jhalokati": "Barishal", "Patuakhali": "Barishal",
    "Pirojpur": "Barishal",
    # Sylhet Division
    "Habiganj": "Sylhet", "Moulvibazar": "Sylhet", "Sunamganj": "Sylhet",
    "Sylhet": "Sylhet",
    # Rangpur Division
    "Dinajpur": "Rangpur", "Gaibandha": "Rangpur", "Kurigram": "Rangpur",
    "Lalmonirhat": "Rangpur", "Nilphamari": "Rangpur",
    "Panchagarh": "Rangpur", "Rangpur": "Rangpur", "Thakurgaon": "Rangpur",
    # Mymensingh Division
    "Jamalpur": "Mymensingh", "Mymensingh": "Mymensingh",
    "Netrokona": "Mymensingh", "Sherpur": "Mymensingh",
}

DIVISIONS: tuple[str, ...] = (
    "Dhaka", "Chattogram", "Khulna", "Rajshahi",
    "Barishal", "Sylhet", "Rangpur", "Mymensingh",
)

# alias (lowercase) -> canonical district
ALIASES: dict[str, str] = {
    "chittagong": "Chattogram", "ctg": "Chattogram",
    "comilla": "Cumilla", "jessore": "Jashore", "barisal": "Barishal",
    "bogra": "Bogura", "coxs bazar": "Cox's Bazar",
    "cox bazar": "Cox's Bazar", "coxbazar": "Cox's Bazar",
    "chapai nawabganj": "Chapainawabganj",
    "brahman baria": "Brahmanbaria", "b baria": "Brahmanbaria",
    "narayanganj": "Narayanganj", "narayangonj": "Narayanganj",
    "narsingdi": "Narsingdi", "norshingdi": "Narsingdi",
    "kishorganj": "Kishoreganj", "kishoregonj": "Kishoreganj",
    "gopalganj": "Gopalganj", "gopalgonj": "Gopalganj",
    "munshiganj": "Munshiganj", "munshigonj": "Munshiganj",
    "manikganj": "Manikganj", "manikgonj": "Manikganj",
    "madaripur": "Madaripur", "shariatpur": "Shariatpur",
    "sariatpur": "Shariatpur", "rajbari": "Rajbari",
    "faridpur": "Faridpur", "tangail": "Tangail",
    "gazipur": "Gazipur", "dhaka": "Dhaka", "dacca": "Dhaka",
    "moulvi bazar": "Moulvibazar", "moulvibazar": "Moulvibazar",
    "habiganj": "Habiganj", "hobiganj": "Habiganj",
    "sunamganj": "Sunamganj", "shunamganj": "Sunamganj",
    "sylhet": "Sylhet", "silet": "Sylhet",
    "khagrachhari": "Khagrachhari", "khagrachari": "Khagrachhari",
    "rangamati": "Rangamati", "bandarban": "Bandarban",
    "lakshmipur": "Lakshmipur", "laxmipur": "Lakshmipur",
    "noakhali": "Noakhali", "feni": "Feni", "chandpur": "Chandpur",
    "bagerhat": "Bagerhat", "chuadanga": "Chuadanga",
    "jhenaidah": "Jhenaidah", "jenaidah": "Jhenaidah",
    "kushtia": "Kushtia", "magura": "Magura", "meherpur": "Meherpur",
    "narail": "Narail", "satkhira": "Satkhira", "khulna": "Khulna",
    "joypurhat": "Joypurhat", "naogaon": "Naogaon", "natore": "Natore",
    "pabna": "Pabna", "sirajganj": "Sirajganj", "sirajgonj": "Sirajganj",
    "rajshahi": "Rajshahi",
    "barguna": "Barguna", "bhola": "Bhola", "jhalokati": "Jhalokati",
    "jhalakathi": "Jhalokati", "patuakhali": "Patuakhali",
    "pirojpur": "Pirojpur",
    "dinajpur": "Dinajpur", "gaibandha": "Gaibandha",
    "kurigram": "Kurigram", "lalmonirhat": "Lalmonirhat",
    "nilphamari": "Nilphamari", "panchagarh": "Panchagarh",
    "thakurgaon": "Thakurgaon", "rangpur": "Rangpur",
    "jamalpur": "Jamalpur", "mymensingh": "Mymensingh",
    "netrokona": "Netrokona", "netrakona": "Netrokona",
    "sherpur": "Sherpur",
    # Bangla script
    "ঢাকা": "Dhaka", "গাজীপুর": "Gazipur", "নারায়ণগঞ্জ": "Narayanganj",
    "নরসিংদী": "Narsingdi", "টাঙ্গাইল": "Tangail", "ফরিদপুর": "Faridpur",
    "চট্টগ্রাম": "Chattogram", "কুমিল্লা": "Cumilla", "কক্সবাজার": "Cox's Bazar",
    "নোয়াখালী": "Noakhali", "ফেনী": "Feni", "চাঁদপুর": "Chandpur",
    "খুলনা": "Khulna", "যশোর": "Jashore", "কুষ্টিয়া": "Kushtia",
    "সাতক্ষীরা": "Satkhira", "রাজশাহী": "Rajshahi", "বগুড়া": "Bogura",
    "পাবনা": "Pabna", "সিরাজগঞ্জ": "Sirajganj", "বরিশাল": "Barishal",
    "পটুয়াখালী": "Patuakhali", "ভোলা": "Bhola", "সিলেট": "Sylhet",
    "হবিগঞ্জ": "Habiganj", "মৌলভীবাজার": "Moulvibazar",
    "সুনামগঞ্জ": "Sunamganj", "রংপুর": "Rangpur", "দিনাজপুর": "Dinajpur",
    "কুড়িগ্রাম": "Kurigram", "ময়মনসিংহ": "Mymensingh",
    "জামালপুর": "Jamalpur", "শেরপুর": "Sherpur",
    "ব্রাহ্মণবাড়িয়া": "Brahmanbaria", "লক্ষ্মীপুর": "Lakshmipur",
    "বান্দরবান": "Bandarban", "রাঙ্গামাটি": "Rangamati",
    "খাগড়াছড়ি": "Khagrachhari", "ঝিনাইদহ": "Jhenaidah",
    "মাগুরা": "Magura", "নড়াইল": "Narail", "বাগেরহাট": "Bagerhat",
    "চুয়াডাঙ্গা": "Chuadanga", "মেহেরপুর": "Meherpur",
    "নওগাঁ": "Naogaon", "নাটোর": "Natore", "জয়পুরহাট": "Joypurhat",
    "চাঁপাইনবাবগঞ্জ": "Chapainawabganj", "বরগুনা": "Barguna",
    "ঝালকাঠি": "Jhalokati", "পিরোজপুর": "Pirojpur",
    "গাইবান্ধা": "Gaibandha", "লালমনিরহাট": "Lalmonirhat",
    "নীলফামারী": "Nilphamari", "পঞ্চগড়": "Panchagarh",
    "ঠাকুরগাঁও": "Thakurgaon", "নেত্রকোণা": "Netrokona",
    "কিশোরগঞ্জ": "Kishoreganj", "গোপালগঞ্জ": "Gopalganj",
    "মাদারীপুর": "Madaripur", "মুন্সিগঞ্জ": "Munshiganj",
    "মানিকগঞ্জ": "Manikganj", "রাজবাড়ী": "Rajbari",
    "শরীয়তপুর": "Shariatpur",
}

# Curated upazila/thana/area -> candidate districts. More than one
# candidate means the name alone is ambiguous and needs confirmation.
PLACES: dict[str, tuple[str, ...]] = {
    # Ambiguous names (same name in several districts)
    "kaliganj": ("Gazipur", "Jhenaidah", "Lalmonirhat", "Satkhira"),
    "mohammadpur": ("Dhaka", "Magura"),
    "sadar": (),  # generic, ignored as a place signal
    # Dhaka district
    "savar": ("Dhaka",), "keraniganj": ("Dhaka",), "dhamrai": ("Dhaka",),
    "nawabganj": ("Dhaka",), "dohar": ("Dhaka",),
    "mirpur": ("Dhaka",), "uttara": ("Dhaka",), "gulshan": ("Dhaka",),
    "banani": ("Dhaka",), "dhanmondi": ("Dhaka",), "motijheel": ("Dhaka",),
    "jatrabari": ("Dhaka",), "demra": ("Dhaka",), "badda": ("Dhaka",),
    "rampura": ("Dhaka",), "khilgaon": ("Dhaka",), "mohakhali": ("Dhaka",),
    "tejgaon": ("Dhaka",), "pallabi": ("Dhaka",), "kafrul": ("Dhaka",),
    "bashundhara": ("Dhaka",), "aftabnagar": ("Dhaka",),
    "lalbagh": ("Dhaka",), "hazaribagh": ("Dhaka",), "kamrangirchar": ("Dhaka",),
    "shyampur": ("Dhaka",), "kadamtali": ("Dhaka",), "sutrapur": ("Dhaka",),
    "kotwali": ("Dhaka",), "wari": ("Dhaka",), "gandaria": ("Dhaka",),
    "khilkhet": ("Dhaka",), "airport": ("Dhaka",), "cantonment": ("Dhaka",),
    "adabor": ("Dhaka",), "shah ali": ("Dhaka",), "turag": ("Dhaka",),
    "dakshinkhan": ("Dhaka",), "uttarkhan": ("Dhaka",),
    "sabujbagh": ("Dhaka",), "mugda": ("Dhaka",), "ramna": ("Dhaka",),
    "shahbagh": ("Dhaka",), "new market": ("Dhaka",),
    "dhanmondi 27": ("Dhaka",), "farmgate": ("Dhaka",),
    "karwan bazar": ("Dhaka",), "agargaon": ("Dhaka",),
    "শ্যামলী": ("Dhaka",), "মিরপুর": ("Dhaka",), "উত্তরা": ("Dhaka",),
    "ধানমন্ডি": ("Dhaka",), "গুলশান": ("Dhaka",), "বনানী": ("Dhaka",),
    "সাভার": ("Dhaka",), "যাত্রাবাড়ী": ("Dhaka",), "বাড্ডা": ("Dhaka",),
    "রামপুরা": ("Dhaka",), "মোহাম্মদপুর": ("Dhaka", "Magura"),
    "কালীগঞ্জ": ("Gazipur", "Jhenaidah", "Lalmonirhat", "Satkhira"),
    # Gazipur / Narayanganj / Narsingdi
    "tongi": ("Gazipur",), "kaliakair": ("Gazipur",),
    "kapasia": ("Gazipur",), "sreepur": ("Gazipur",),
    "fatullah": ("Narayanganj",), "rupganj": ("Narayanganj",),
    "sonargaon": ("Narayanganj",), "araihazar": ("Narayanganj",),
    "bandar": ("Narayanganj",), "টঙ্গী": ("Gazipur",),
    "ফতুল্লা": ("Narayanganj",), "রূপগঞ্জ": ("Narayanganj",),
    "palash": ("Narsingdi",), "raipura": ("Narsingdi",),
    "shibpur": ("Narsingdi",), "monohardi": ("Narsingdi",),
    # Chattogram area
    "patiya": ("Chattogram",), "hathazari": ("Chattogram",),
    "sitakunda": ("Chattogram",), "mirsharai": ("Chattogram",),
    "raozan": ("Chattogram",), "rangunia": ("Chattogram",),
    "boalkhali": ("Chattogram",), "anwara": ("Chattogram",),
    "banshkhali": ("Chattogram",), "satkania": ("Chattogram",),
    "lohagara": ("Chattogram",), "chandanaish": ("Chattogram",),
    "teknaf": ("Cox's Bazar",), "ukhia": ("Cox's Bazar",),
    "ramu": ("Cox's Bazar",), "chakaria": ("Cox's Bazar",),
    "maheshkhali": ("Cox's Bazar",), "টেকনাফ": ("Cox's Bazar",),
    "daudkandi": ("Cumilla",), "chauddagram": ("Cumilla",),
    "laksham": ("Cumilla",), "laksam": ("Cumilla",),
    "burichang": ("Cumilla",), "debidwar": ("Cumilla",),
    "muradnagar": ("Cumilla",), "homna": ("Cumilla",),
    "begumganj": ("Noakhali",), "compani ganj": ("Noakhali",),
    "compani": ("Noakhali",), "hatiya": ("Noakhali",),
    "senbagh": ("Noakhali",), "chatkhil": ("Noakhali",),
    "sonaimuri": ("Noakhali",),
    # Khulna / Jashore / Rajshahi / Rangpur / Sylhet / Barishal / Mymensingh
    "dumuria": ("Khulna",), "phultala": ("Khulna",),
    "daulatpur": ("Khulna", "Kushtia"), "sonadanga": ("Khulna",),
    "khalishpur": ("Khulna",), "boyra": ("Khulna",),
    "jhikargacha": ("Jashore",), "keshabpur": ("Jashore",),
    "manirampur": ("Jashore",), "sharsha": ("Jashore",),
    "abhaynagar": ("Jashore",), "bagherpara": ("Jashore",),
    "shah makhdum": ("Rajshahi",), "boalia": ("Rajshahi",),
    "motihar": ("Rajshahi",), "paba": ("Rajshahi",),
    "godagari": ("Rajshahi",), "bagha": ("Rajshahi",),
    "sherpur": ("Bogura", "Sherpur"), "shibganj": ("Bogura", "Chapainawabganj"),
    "gabtali": ("Bogura",), "kahaloo": ("Bogura",),
    "mithapukur": ("Rangpur",), "pirganj": ("Rangpur", "Thakurgaon"),
    "badarganj": ("Rangpur",), "gangachara": ("Rangpur",),
    "beanibazar": ("Sylhet",), "golapganj": ("Sylhet",),
    "bishwanath": ("Sylhet",), "jaintiapur": ("Sylhet",),
    "sreemangal": ("Moulvibazar",), "kulaura": ("Moulvibazar",),
    "barlekha": ("Moulvibazar",), "শ্রীমঙ্গল": ("Moulvibazar",),
    "bakerganj": ("Barishal",), "babuganj": ("Barishal",),
    "gaurnadi": ("Barishal",), "wazirpur": ("Barishal",),
    "trishal": ("Mymensingh",), "bhaluka": ("Mymensingh",),
    "gafargaon": ("Mymensingh",), "ishwarganj": ("Mymensingh",),
    "fulbaria": ("Mymensingh",),
}
