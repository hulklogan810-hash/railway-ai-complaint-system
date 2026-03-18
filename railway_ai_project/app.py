from flask import Flask, render_template, request
import mysql.connector
from textblob import TextBlob
from datetime import datetime

app = Flask(__name__)

# ---------------- DATABASE ----------------
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_PASSWORD",
        database="railway_ai"
    )

# ---------------- AI LOGIC ----------------
def classify_complaint(text):
    text = text.lower()
    if "ac" in text:
        return "AC Issue"
    elif "dirty" in text or "clean" in text:
        return "Cleanliness"
    elif "food" in text:
        return "Catering"
    elif "staff" in text:
        return "Staff Behavior"
    elif "delay" in text:
        return "Train Delay"
    else:
        return "General"

def get_priority(sentiment):
    if sentiment < -0.5:
        return "High"
    elif sentiment < 0:
        return "Medium"
    else:
        return "Low"

# ---------------- ROUTES ----------------
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        userid = request.form["userid"]
        pnr = request.form["pnr"]
        train = request.form["train"]
        complaint = request.form["complaint"]

        category = classify_complaint(complaint)
        sentiment = TextBlob(complaint).sentiment.polarity
        priority = get_priority(sentiment)
        status = "Pending"
        createdat = datetime.now()

        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        INSERT INTO complaints
        (userid, pnrnumber, trainnumber, complainttext, category, sentimentscore, priority, status, createdat)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        cursor.execute(query, (userid, pnr, train, complaint,
                               category, sentiment, priority, status, createdat))
        conn.commit()

        cursor.close()
        conn.close()

        return render_template("result.html",
                               category=category,
                               sentiment=sentiment,
                               priority=priority,
                               status=status)

    return render_template("index.html")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)