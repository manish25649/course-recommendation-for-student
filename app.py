from pathlib import Path

import joblib
import numpy as np
from flask import Flask, render_template, request
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "udemy_job_recommender.joblib"

app = Flask(__name__)

JOB_TO_KEYWORDS = {
    "data analyst": ["data analysis", "excel", "sql", "statistics", "python"],
    "data scientist": ["machine learning", "python", "statistics", "deep learning"],
    "web developer": ["web development", "javascript", "html", "css", "react", "node"],
    "backend developer": ["api", "python", "java", "node", "databases"],
    "frontend developer": ["javascript", "react", "css", "html", "ui"],
    "accountant": ["accounting", "finance", "excel", "tax", "bookkeeping"],
    "digital marketer": ["marketing", "seo", "social media", "branding"],
    "project manager": ["project management", "agile", "scrum", "leadership"],
}

MODEL = None


def load_model_artifact():
    if not MODEL_PATH.exists():
        return None

    artifact = joblib.load(MODEL_PATH)
    data = artifact.get("data")

    if data is None or data.empty:
        return None

    expected_columns = [
        "course_title",
        "subject",
        "level",
        "is_paid",
        "price",
        "num_subscribers",
        "num_reviews",
        "engagement_score",
    ]

    for col in expected_columns:
        if col not in data.columns:
            if col == "is_paid":
                data[col] = False
            elif col in {"price", "num_subscribers", "num_reviews", "engagement_score"}:
                data[col] = 0.0
            else:
                data[col] = ""

    artifact["data"] = data
    return artifact


def expand_job_query(job_title: str) -> str:
    normalized_title = str(job_title).strip().lower()
    terms = [normalized_title]

    for role, keywords in JOB_TO_KEYWORDS.items():
        if role in normalized_title or normalized_title in role:
            terms.extend(keywords)

    return " ".join(dict.fromkeys(terms))


def recommend_courses(job_title: str, top_n: int = 8, paid_preference=None, max_price=None):
    if MODEL is None:
        return []

    vectorizer = MODEL["vectorizer"]
    matrix = MODEL["matrix"]
    courses = MODEL["data"].copy()

    query = expand_job_query(job_title)
    query_vector = vectorizer.transform([query])
    similarities = cosine_similarity(query_vector, matrix).ravel()

    courses["similarity"] = similarities

    if paid_preference is not None:
        courses = courses[courses["is_paid"] == bool(paid_preference)]

    if max_price is not None:
        courses = courses[courses["price"] <= float(max_price)]

    if courses.empty:
        return []

    max_engagement = float(courses["engagement_score"].max())
    if max_engagement <= 0:
        normalized_engagement = np.zeros(len(courses), dtype=float)
    else:
        normalized_engagement = courses["engagement_score"].to_numpy(dtype=float) / max_engagement

    courses["final_score"] = courses["similarity"] * 0.8 + normalized_engagement * 0.2

    recommendations = (
        courses.sort_values("final_score", ascending=False)
        .head(top_n)
        .loc[
            :,
            [
                "course_title",
                "subject",
                "level",
                "is_paid",
                "price",
                "num_subscribers",
                "num_reviews",
                "similarity",
                "final_score",
            ],
        ]
    )

    return recommendations.to_dict(orient="records")


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    results = []
    form_data = {
        "job_title": "",
        "top_n": 8,
        "course_type": "all",
        "max_price": "",
    }

    if request.method == "POST":
        form_data["job_title"] = request.form.get("job_title", "").strip()
        form_data["top_n"] = int(request.form.get("top_n", 8) or 8)
        form_data["course_type"] = request.form.get("course_type", "all")
        form_data["max_price"] = request.form.get("max_price", "").strip()

        if not form_data["job_title"]:
            error = "Please enter a job role to get recommendations."
        elif MODEL is None:
            error = "Model file not found. Run train.ipynb first to generate models/udemy_job_recommender.joblib."
        else:
            if form_data["course_type"] == "paid":
                paid_preference = True
            elif form_data["course_type"] == "free":
                paid_preference = False
            else:
                paid_preference = None

            max_price = None
            if form_data["max_price"]:
                try:
                    max_price = float(form_data["max_price"])
                except ValueError:
                    error = "Max price must be a valid number."

            if error is None:
                results = recommend_courses(
                    job_title=form_data["job_title"],
                    top_n=form_data["top_n"],
                    paid_preference=paid_preference,
                    max_price=max_price,
                )
                if not results:
                    error = "No matching courses found for your filters. Try broadening the criteria."

    return render_template("index.html", results=results, error=error, form_data=form_data)


@app.route("/health", methods=["GET"])
def health():
    return {
        "status": "ok",
        "model_loaded": MODEL is not None,
        "model_path": str(MODEL_PATH),
    }


if __name__ == "__main__":
    MODEL = load_model_artifact()
    app.run(debug=True)
else:
    MODEL = load_model_artifact()
