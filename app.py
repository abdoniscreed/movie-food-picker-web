import random
from typing import List, Optional, Tuple

from flask import Flask, render_template, request

app = Flask(__name__)

MAX_TEXT_LENGTH = 2000


def parse_lines_to_choices(text: str) -> List[str]:
    """
    Turn a multiline textbox into a clean list of choices.
    - Splits by newlines
    - Trims whitespace
    - Drops empties
    """
    if not text:
        return []
    lines = [line.strip() for line in text.splitlines()]
    return [line for line in lines if line]


def pick_random(items: List[str]) -> Optional[str]:
    return random.choice(items) if items else None


def generate_combo(
    manual_movies_text: str,
    manual_foods_text: str
) -> Tuple[Optional[str], Optional[str], List[str]]:
    warnings: List[str] = []

    movies = parse_lines_to_choices(manual_movies_text)
    foods = parse_lines_to_choices(manual_foods_text)

    if not movies:
        warnings.append("Add at least 1 movie (one per line).")
    if not foods:
        warnings.append("Add at least 1 food (one per line).")

    if warnings:
        return None, None, warnings

    return pick_random(movies), pick_random(foods), warnings


@app.get("/")
def index_get():
    return render_template(
        "index.html",
        manual_movies="",
        manual_foods="",
        movie_pick=None,
        food_pick=None,
        warnings=[],
    )


@app.post("/roll")
def roll_post():
    manual_movies = request.form.get("manual_movies", "")
    manual_foods = request.form.get("manual_foods", "")

    # Server-side input size limit (protects even if someone bypasses maxlength in the browser)
    if len(manual_movies) > MAX_TEXT_LENGTH or len(manual_foods) > MAX_TEXT_LENGTH:
        return render_template(
            "index.html",
            manual_movies=manual_movies[:MAX_TEXT_LENGTH],
            manual_foods=manual_foods[:MAX_TEXT_LENGTH],
            movie_pick=None,
            food_pick=None,
            warnings=[f"Input too long. Please keep each box under {MAX_TEXT_LENGTH} characters."],
        )

    movie_pick, food_pick, warnings = generate_combo(manual_movies, manual_foods)

    return render_template(
        "index.html",
        manual_movies=manual_movies,
        manual_foods=manual_foods,
        movie_pick=movie_pick,
        food_pick=food_pick,
        warnings=warnings,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
