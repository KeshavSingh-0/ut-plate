# UT Plate for Everyone

A meal planner for UT Austin dining halls (J2, JCL, Kins) that works for anyone. It reads the daily menus and suggests what to eat, and how many portions, to hit your own calorie and nutrient targets.

- **Diet:** tick **Vegetarian**, **Vegan**, or both to see either kind. Tick "No diet" to see everything.
- **Dishes are sorted by their ingredient lists.** UT's own Veggie/Vegan icons are missing on many dishes and wrong on some, so `diet.py` reads each dish's ingredients instead. Dishes with no ingredient list are hidden unless you turn on "show unverified".
- **Avoid:** dairy, eggs, gluten, soy, peanuts, tree nuts, sesame, fish, shellfish.
- **Targets:** use the calculator (sex, age, weight, height, activity, goal) or type your own numbers for any nutrient.
- Pick which halls you use, build your own starter meal and let the planner fill in the rest, add foods from outside the halls, and track your week.

Everything you enter is saved in your own browser. Nothing is sent anywhere.

## Run your own copy

1. Fork this repo (or copy the `generic` folder into your own).
2. Turn on **Settings → Pages** (branch `main`, root). Your app is at `https://YOUR-NAME.github.io/REPO/generic/`.
3. Run the **Update dining menus** Action once. The first run reads every label and takes a while.

Ingredient lists come from UT's nutrition label pages and the classifier is keyword based, so check labels yourself if a restriction is medical (allergies in particular).
