from flask import Flask, request, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Multiplication Table</title>
</head>
<body>

    <h2>Enter a Number</h2>

    <form method="POST">
        <input type="number" name="number" required>
        <button type="submit">Generate Table</button>
    </form>

    {% if number is not none %}
        <h3>Table of {{ number }}</h3>
        <ul>
            {% for i in range(1, 11) %}
                <li>{{ number }} x {{ i }} = {{ number * i }}</li>
            {% endfor %}
        </ul>
    {% endif %}

</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    number = None

    if request.method == "POST":
        number = int(request.form.get("number"))

    return render_template_string(HTML, number=number)


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)