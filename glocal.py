#---------------- GLOBAL MODULE LEVEL CODE--------------------:
import requests #LIBS

app = Flask(__name__) #app object

DATABASE = "experts.db" #GLobal string variable

#----------------- LOCAL / ROUTE-LEVEL CODE ----------:
@app.route('/') 
def index():
    local_var = "local variable"
    # Display the web page containing the form:
    return render_template("index.html")

#----------- START SERVER WHEN THIS FILE IS RUN DIRECTLY--------------:
if __name__ == "__main__":
    app.run(debug=True)


