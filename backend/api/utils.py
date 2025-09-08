# api/utils.py

import re

SPORT_KEYWORDS = [
    # Clothing
    "t-shirt", "shirt", "jersey", "tank", "sweatshirt", "hoodie", "tracksuit", "jacket",
    "short", "pant", "legging", "trouser", "tight", "compression", "sweatpant",
    # Footwear
    "shoe", "sneaker", "trainer", "cleat", "boot", "slipper", "running", "footwear",
    # Accessories
    "sock", "cap", "hat", "glove", "belt", "sleeve", "armband", "headband", "bandana",
    "bag", "backpack", "duffle", "gym bag", "sports bag", "hydration pack",
    # Sports Gear
    "sports", "workout", "training", "fitness", "yoga", "exercise", "cycling", "football",
    "basketball", "tennis", "badminton", "cricket", "golf", "gym",
    # Wearables
    "wear", "activewear", "athleisure", "outdoor", "performance"
]

EXCLUDED_CATEGORIES = {
    "beauty", "fragrances", "furniture", "groceries", "home-decoration", "lighting",
    "kitchen", "laptops", "smartphones"
}

EXCLUDED_KEYWORDS = [
    "heel", "high heel", "highheel", "highheels", "stiletto", "pump", "loafer", "sandal", 
    "espadrille", "bootie", "platform", "peep-toe", "kitten heel", "dress shoe",
    "mascara", "lipstick", "eyeshadow", "perfume", "nail", "makeup", "sunscreen",
    "macbook", "laptop", "smartphone", "tablet", "tv", "monitor", "speaker",
    "strainer", "pot", "pan", "sieve", "fryer", "blender", "microwave", "toaster",
    "sofa", "chair", "mirror", "lamp", "frame", "table", "furniture", "sportswear",
]

def normalize(text):
    return re.sub(r'[^a-zA-Z0-9 ]+', ' ', text.lower())

def is_sportswear(title, category="", tags=[]):
    if not title:
        return False

    # Normalize all inputs for consistent filtering
    title = normalize(title)
    category = normalize(category or "")
    tags_str = normalize(" ".join(tags))

    # 1. Exclude if bad category
    if category in EXCLUDED_CATEGORIES:
        return False

    # 2. Exclude if any keyword appears — STRONG EXCLUSION
    if any(bad_kw in title for bad_kw in EXCLUDED_KEYWORDS):
        return False
    if any(bad_kw in tags_str for bad_kw in EXCLUDED_KEYWORDS):
        return False

    # 3. Include only if sports keyword appears
    if any(kw in title for kw in SPORT_KEYWORDS):
        return True
    if any(kw in tags_str for kw in SPORT_KEYWORDS):
        return True
    if any(kw in category for kw in SPORT_KEYWORDS):
        return True

    return False


def is_valid_image(url):
    return url and url.startswith("http") and not url.endswith(".svg")
