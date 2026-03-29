# VITYARTHI AIML Fundamentals Submission

This project is a VITYARTHI submission for Fundamentals in AIML for students.

It builds an end-to-end course recommendation system that:

1. Trains a recommendation model from Udemy course data in a notebook.
2. Saves the trained model artifact.
3. Serves recommendations through a professional Flask website interface.

## Project Goals

- Help students map a target job role to relevant Udemy courses.
- Demonstrate a complete AIML workflow: data cleaning, model training, evaluation, model persistence, and web deployment.
- Provide a practical student-focused project that can be run locally and deployed online.

## Repository Structure

- dataset/udemy_courses.csv.xls: Raw Udemy dataset used in training.
- train.ipynb: Full training workflow with markdown explanations and code cells.
- models/udemy_job_recommender.joblib: Saved model artifact from training.
- app.py: Flask backend that loads the model and serves recommendations.
- templates/index.html: Web UI layout.
- static/css/styles.css: Professional website styling.
- static/js/app.js: Frontend enhancement animations.
- requirements.txt: Python dependencies.

## Part 1: Training Process in train.ipynb

The notebook is organized as an explain-and-run pipeline.

### 1) Load Libraries and Dataset

- Uses pandas, numpy, scikit-learn, matplotlib, and joblib.
- Reads dataset/udemy_courses.csv.xls with fallback loading logic.
- Prints shape and preview rows for verification.

### 2) Data Audit

- Inspects column names.
- Checks missing values.
- Checks data types.

This step helps identify what requires cleaning before training.

### 3) Data Cleaning and Preparation

- Standardizes column names.
- Handles optional column naming differences such as num_lecture vs num_lectures.
- Converts numeric fields safely with coercion and fill values.
- Normalizes is_paid to boolean.
- Parses published_timestamp to datetime when present.
- Cleans text fields: course_title, subject, level.
- Removes duplicate records.
- Builds a unified text feature course_text for recommendation matching.
- Creates engagement_score from subscribers and reviews.

### 4) Data Comparison and Analysis

- Subject-level comparison: number of courses and average metrics.
- Paid vs free comparison.
- Level-wise comparison.
- Visual chart for top subjects by number of courses.

This validates dataset quality and provides interpretable insights.

### 5) Train and Compare Model Variants

Notebook compares two TF-IDF variants:

1. Unigram model.
2. Unigram + bigram model.

Evaluation logic:

- Uses subject terms as proxy queries.
- Computes top-k recommendations using cosine similarity.
- Measures mean engagement of recommended courses.

The model with better average engagement is selected.

### 6) Save Trained Artifact

Saves model components into models/udemy_job_recommender.joblib:

- Selected model name.
- Trained TF-IDF vectorizer.
- TF-IDF matrix.
- Cleaned course dataframe with required features.

### 7) Bot-Style Recommendation Function

Notebook builds a function that:

- Accepts a job title.
- Expands it with mapped keywords (example: Data Analyst -> SQL, Excel, Statistics).
- Scores courses using similarity + engagement blend.
- Returns top recommendations with filters.

### 8) Interactive Test in Notebook

Final cell asks for job input and displays recommendations to validate model behavior.

## Part 2: Website Overview (Flask)

The website turns the trained model into an interactive product interface.

### Backend (app.py)

- Loads model artifact from models/udemy_job_recommender.joblib.
- Exposes route / for form submission and recommendations.
- Supports filters:
	- Number of results.
	- Course type (all, paid, free).
	- Maximum price.
- Includes /health endpoint for deployment health checks.

### Frontend (HTML/CSS/JS)

- Professional and responsive design.
- Job role input + filter controls.
- Result cards showing:
	- Course title
	- Subject and level
	- Paid/free and price
	- Subscriber/review stats
	- Similarity and final score
- Includes smooth reveal animations for better UX.

## Run Locally

### 1) Install dependencies

```bash
pip install -r requirements.txt
```

### 2) Ensure model exists

Run train.ipynb fully so this file is generated:

- models/udemy_job_recommender.joblib

### 3) Start Flask app

```bash
python app.py
```

### 4) Open in browser

http://127.0.0.1:5000

### 5) Optional health check

http://127.0.0.1:5000/health

## Part 3: Deployment Guide

This section covers practical deployment for a student project.

### Option A: Deploy on Render

#### Step 1

Push project to GitHub.

#### Step 2

On Render, create a new Web Service and connect the repository.

#### Step 3

Set build and start commands:

- Build command: pip install -r requirements.txt
- Start command: gunicorn wsgi:app

#### Step 4

Make sure models/udemy_job_recommender.joblib exists in the repository or is produced during build.

#### Step 5

Deploy and verify using /health endpoint.

### Option B: Deploy on PythonAnywhere

#### Step 1

Upload project or clone from GitHub.

#### Step 2

Create virtual environment and install requirements.

#### Step 3

Configure WSGI file to import app from wsgi.py.

#### Step 4

Reload web app and test /health endpoint.

## Recommended Demo Flow (For Submission)

1. Open train.ipynb and show markdown-guided training steps.
2. Run final notebook cell with a sample job role.
3. Start website and show role-based recommendations.
4. Show filters (paid/free, max price) and explain score interpretation.
5. Open /health to demonstrate deploy-readiness.

## Future Improvements

- Add user login and saved learning plans.
- Add direct Udemy URL output in cards when URL is available.
- Use semantic embeddings to improve role-course matching.
- Add feedback loop from user clicks to improve ranking.

## License and Academic Note

This project is intended for educational use as a VITYARTHI Fundamentals in AIML student submission.
