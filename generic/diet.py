"""Classify a dish as vegan / vegetarian / meat / unknown from its INGREDIENTS text.

We deliberately ignore UT's own Veggie/Vegan icons: they are missing on many dishes and wrong on some.
"""
import re

MEAT = r"""beef|pork|bacon|\bham\b|hamburger|sausage|pepperoni|salami|prosciutto|pancetta|chorizo|bratwurst|hot ?dogs?|meatball|
pastrami|brisket|jerky|chicken|turkey|\bduck\b|\blamb\b|veal|bison|venison|\bmeats?\b|gelatin|\blard\b|tallow|suet|
bone broth|\bfish\b|salmon|\btuna\b|\bcod\b|tilapia|anchov|sardine|mahi|trout|catfish|shrimp|prawn|crab|lobster|
\bclams?\b|oyster|mussel|scallop|squid|calamari|carmine|cochineal|isinglass|escargot|foie"""
NONVEGAN = r"""milk|butter|cheese|cheddar|mozzarella|parmesan|parmigiano|romano|feta|ricotta|provolone|gouda|swiss|asiago|
mascarpone|gorgonzola|queso|paneer|cream|whey|casein|lactose|yogh?urt|ghee|kefir|custard|\beggs?\b|albumen|albumin|
\bhoney\b|mayonnaise|\bdairy\b|buttermilk|lactalbumin|\bshellac\b|aioli|ranch"""
# phrases that contain a trigger word but are plant-based
SAFE = r"""(vegetarian|vegan|veggie|meatless|meat[- ]free|plant[- ]based|imitation|faux) (fish|chicken|beef|pork|bacon|sausage|meat|crab|shrimp|ham|turkey|burger)s?( sauce)?|
cocoa butter|peanut butter|almond butter|cashew butter|nut butter|sunflower butter|shea butter|seed butter|soy butter|
coconut (milk|cream)|(almond|soy|oat|rice|cashew|hemp|pea|plant|nut|vegan) milk|eggplant|cream of tartar|
vegan (butter|cheese|cream|mayo\w*|egg)|plant[- ]based (butter|cheese|cream|egg|chicken|beef|meat|sausage)|
(soy|tofu|oat|almond|cashew|coconut) (yogurt|yoghurt|cream|cheese)|butternut|buttercup|sunbutter|ice cream sandwich cookie"""
ALLERGENS = {
    "dairy": r"milk|butter|cheese|cream|whey|casein|lactose|yogh?urt|ghee|custard|dairy|mozzarella|cheddar|parmesan|feta",
    "egg": r"\beggs?\b|albumen|albumin|mayonnaise|aioli",
    "gluten": r"wheat|barley|\brye\b|gluten|semolina|farro|spelt|malt\b|couscous|flour tortilla|bulgur|seitan",
    "soy": r"\bsoy|tofu|tempeh|edamame|miso",
    "peanut": r"peanut",
    "treenut": r"almond|walnut|pecan|cashew|pistachio|hazelnut|macadamia|brazil nut|pine nut|tree nut",
    "sesame": r"sesame|tahini",
    "fish": r"\bfish\b|salmon|\btuna\b|anchov|\bcod\b|tilapia|sardine|mahi|trout",
    "shellfish": r"shrimp|prawn|crab|lobster|\bclams?\b|oyster|mussel|scallop",
}
ICON_TAGS = {"milk": "dairy", "eggs": "egg", "wheat": "gluten", "soy": "soy", "peanuts": "peanut", "tree_nuts": "treenut",
             "sesame": "sesame", "fish": "fish", "shellfish": "shellfish"}
MEAT_ICONS = {"beef", "pork", "fish", "shellfish", "poultry", "chicken"}


def _rx(p):
    return re.compile(p.replace("\n", ""), re.I)


PRODUCE_RX = re.compile(r"(fresh |whole |sliced |diced )?(orange|apple|banana|pear|grapes?|melon|cantaloupe|honeydew|watermelon|pineapple|"
                        r"peach|plum|kiwi|berries|strawberries|blueberries|mango|grapefruit|clementine|tangerine|jalapeno corn|corn)s?( slices| wedges)?", re.I)
MEAT_RX, NONVEGAN_RX, SAFE_RX = _rx(MEAT), _rx(NONVEGAN), _rx(SAFE)
ALLERGEN_RX = {k: _rx(v) for k, v in ALLERGENS.items()}


def cut(ingredients):
    return re.split(r"may contain|contains? (?:traces|the following)|produced in|processed in", ingredients, flags=re.I)[0]


def classify(name, ingredients, icons):
    """Return (diet, tags). diet is vegan | vegetarian | meat | unknown."""
    icons = set(icons)
    tags = {ICON_TAGS[i] for i in icons if i in ICON_TAGS}
    ing = (ingredients or "").strip()
    if len(ing) < 8 and PRODUCE_RX.fullmatch(name.strip()):   # plain fruit/veg labels have no ingredient list
        return "vegan", sorted(tags)
    if len(ing) < 8:                                   # no ingredient list to check
        diet = "meat" if MEAT_ICONS & icons else "unknown"
        return diet, sorted(tags)
    raw = cut(ing)
    text = SAFE_RX.sub(" ", raw)                    # plant-based "milk"/"butter" etc. don't count for diet or dairy
    for k, rx in ALLERGEN_RX.items():
        if rx.search(text if k in ("dairy", "egg") else raw):
            tags.add(k)
    if MEAT_RX.search(text) or MEAT_ICONS & icons:
        return "meat", sorted(tags)
    if NONVEGAN_RX.search(text) or {"milk", "eggs"} & icons:
        return "vegetarian", sorted(tags)
    return "vegan", sorted(tags)
