"""
Flask-ifying LECTURE 4 CLI app
This time, we use a web browser for interaction.
paste this into the URL box on the webpage when you get there:
https://www.spacefoundation.org/events/the-state-of-space/

"""


"""
PART 1: import the necessary libraries:
"""
import requests
from bs4 import BeautifulSoup
import sqlite3
from flask import Flask, render_template, request #<= new part for Flask
from urllib.parse import urlparse #<new so we can validate the URL 

"""
PART 2: DEFINE GLOBAL MODULE-LEVEL VARIABLES: #global versus local variables - this is new to you
"""
app = Flask(__name__) #Flask app object

DATABASE = "experts.db" #a string

"""
PART 3: MODULE-LEVEL DATABASE SETUP PROCEDURE:
"""
db = sqlite3.connect(DATABASE) #string is passed here to create a database connection
c = db.cursor()
# Create main table if it does not already exist
c.execute("""
CREATE TABLE IF NOT EXISTS experts_table (
    expert_name TEXT PRIMARY KEY,
    designation TEXT,
    source_url TEXT
)
""")
# Sew it up
db.commit()
db.close()


"""
PART 4: INDEX FLASK ROUTE: (new to you)
"""

@app.route('/') #this is the main page of the web app - was this in the requirements? hmm.
def index():
    # Display the web page containing the form
    return render_template("index.html", records=None)


"""
PART 5: LOCAL ROUTE-LEVEL CODE WHICH ADDRESS REQUIREMENTS/ISSUES:
"""
@app.route('/search', methods=['POST'])
def search():
    #Get variables from web form instead of input() in the terminal
    url = request.form["url"].strip()
    wipe = request.form["wipe"].strip().lower()
    limit_exp = request.form["limit_exp"].strip()

    #Open database
    db = sqlite3.connect("experts.db")
    c = db.cursor()

    # Wipe existing records if user requested
    if wipe == "y":
        c.execute("DELETE FROM experts_table")
        db.commit()

    #R1.1 Fetch the public web page
    #DFD 1.0 / UML Fetching
    page = requests.get(url)
    soup = BeautifulSoup(page.text, "html.parser")

    #R1.2 Extract expert information from the HTML - DFD 2.0 / UML Parsing
    #R1.2 Sub-issue:validate speakers and experts

    speakers = soup.find("h2", string="Speakers")
    experts = None

    if speakers is None:
        db.close()
        return render_template(
            "index.html",
            records=None,
            message="Speakers section not found."
        )
    else:
        experts = speakers.find_all_next(
            "h3",
            limit=int(limit_exp)
        )

    #R1.3 Store expert records in SQLite - DFD 3.0 / UML Saving / D1
    for expert in experts:
        # Expert name
        name = expert.text.strip()

        # Expert designation
        designation_tag = expert.find_next("p")

        designation = (
            designation_tag.text.strip()
            if designation_tag
            else None
        )

        # Store record
        c.execute("""
            INSERT OR IGNORE INTO experts_table
            (expert_name, designation, source_url)
            VALUES (?, ?, ?)
        """, (name, designation, url))


    db.commit()

    #R1.4 Display the expert list on the web page - DFD 4.0 / Use Case / UML Displaying
    c.execute("""
    SELECT expert_name, designation, source_url
    FROM experts_table
    """)

    records = c.fetchall()

    db.close()

    # Instead of print(), send the results to the web page
    return render_template(
        "index.html",
        records=records
    )

#----------- START SERVER WHEN THIS FILE IS RUN DIRECTLY--------------:
if __name__ == "__main__":
    app.run(debug=True)