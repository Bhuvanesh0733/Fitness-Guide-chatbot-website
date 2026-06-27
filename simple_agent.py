import pandas as pd
import random
import os

_df=pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fitness_reviews.csv"))

FOODS={
    "chicken breast": 165, "salmon": 208, "boiled egg": 78, "oatmeal": 150,
    "brown rice": 216, "sweet potato": 86, "broccoli": 55, "apple": 95,
    "banana": 105, "almonds (28g)": 164, "protein shake": 200, "grilled tofu": 144,
    "greek yogurt": 100, "quinoa": 222, "spinach": 23
}

RULES=[
    ({"calorie","food","nutrition","diet","meal"}, "_diet"),
    ({"core","abs","stomach","plank"}, "For core: planks (hold 60s), crunches, Russian twists, leg raises, and mountain climbers."),
    ({"arm","bicep","tricep","curl"}, "For arms: bicep curls, tricep dips, push-ups, hammer curls, and overhead extensions."),
    ({"leg","thigh","calf","glute","squat","lunge"}, "For legs: squats, lunges, deadlifts, step-ups, and calf raises."),
    ({"shoulder","chest","back","bench","pull"}, "For upper body: bench press, pull-ups, shoulder press, rows, and dips."),
    ({"cardio","stamina","endurance","run","hiit"}, "For cardio: running, cycling, HIIT intervals, swimming, or jump rope work well."),
    ({"flex","stretch","yoga","mobility","pilates"}, "For flexibility: yoga flows, pilates, and dynamic stretching daily for best results."),
    ({"weight","fat","slim","burn","loss","deficit"}, "For fat loss: combine cardio with strength training and maintain a moderate calorie deficit."),
    ({"beginner","start","new","first"}, "As a beginner: bodyweight squats, push-ups, planks, walking lunges, and light dumbbell rows."),
    ({"home","equipment","no gym"}, "At home: push-ups, squats, burpees, lunges, planks, jumping jacks, and resistance bands."),
    ({"recover","rest","sore","sleep","injury"}, "For recovery: stretch, light walking, proper hydration, 7-9h sleep, and foam rolling."),
    ({"motivat","consist","habit","goal","track"}, "Set small weekly goals, track progress in a log, and find an accountability partner.")
]

CATEGORY_MAP={
    "core": "core", "abs": "core", "stomach": "core", "plank": "core",
    "arm": "arm", "bicep": "arm", "tricep": "arm",
    "leg": "leg", "thigh": "leg", "calf": "leg", "glute": "leg", "squat": "leg", "lunge": "leg",
    "shoulder": "upper", "chest": "upper", "back": "upper", "bench": "upper",
    "cardio": "cardio", "stamina": "cardio", "run": "cardio", "hiit": "cardio",
    "flex": "flexibility", "stretch": "flexibility", "yoga": "flexibility",
    "weight": "weight", "fat": "weight", "burn": "weight",
    "diet": "diet", "calorie": "diet", "food": "diet", "nutrition": "diet",
    "recover": "recovery", "rest": "recovery", "sore": "recovery"
}

def _suggest_food(calories):
    opts=[f"{f} ({c} kcal)" for f,c in FOODS.items() if c<=calories]
    if not opts:
        return "No single item found under that limit. Try combining smaller options."
    return "Options under your limit: " + ", ".join(random.sample(opts, min(3, len(opts))))

def _detect_category(words):
    for word in words:
        for key,cat in CATEGORY_MAP.items():
            if key in word:
                return cat
    return None

def fitness_agent(question):
    q=question.lower()
    words=q.split()
    word_set=set(words)
    for keywords,response in RULES:
        if word_set & keywords or any(any(k in w for k in keywords) for w in words):
            if response=="_diet":
                for word in words:
                    if word.isdigit():
                        return _suggest_food(int(word)), "diet"
                return "Focus on lean protein, whole grains, vegetables, and healthy fats. Give me a calorie target for specific food suggestions.", "diet"
            return response, _detect_category(words)
    return "A balanced mix of cardio, strength, and flexibility training is always a solid foundation.", None

def get_random_review(category):
    if category:
        filtered=_df[_df["review"].str.lower().str.contains(category, na=False)]
        if not filtered.empty:
            row=filtered.sample(1).iloc[0]
            return f"{row['review']} (Rating: {row['rating']}/5)"
    row=_df.sample(1).iloc[0]
    return f"{row['review']} (Rating: {row['rating']}/5)"
