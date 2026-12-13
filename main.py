
from flask import Flask, session, jsonify, render_template_string
import random
import math
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")


HTML = """
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gold Clicker</title>
<style>
    body {
        background: #171923;
        color: white;
        font-family: Arial, sans-serif;
        text-align: center;
        padding: 40px 15px;
    }
    .game {
        max-width: 420px;
        margin: auto;
        background: #252a3a;
        padding: 30px;
        border-radius: 20px;
    }
    h1 { color: #ffd43b; }
    .gold {
        font-size: 38px;
        color: #ffd43b;
        margin: 25px;
    }
    button {
        border: none;
        border-radius: 12px;
        padding: 16px 25px;
        font-size: 18px;
        cursor: pointer;
        margin: 8px;
    }
    #clickButton {
        background: #f5bd35;
        color: #222;
        font-weight: bold;
        width: 85%;
        height: 90px;
        font-size: 24px;
    }
    #buyButton {
        background: #5865f2;
        color: white;
        width: 85%;
    }
    button:hover { opacity: 0.85; }
    .info {
        color: #b8c0d9;
        margin: 12px;
    }
</style>
</head>
<body>
<div class="game">
    <h1>GOLD CLICKER</h1>

    <div class="gold">
        🪙 <span id="gold">0</span>
    </div>

    <p class="info">
        클릭당 획득 골드:
        <b id="power">1</b>
    </p>

    <button id="clickButton">GOLD 획득!</button>

    <hr style="border-color:#454b60; margin:30px 0;">

    <h2>🛒 업그레이드 상점</h2>

    <p>클릭당 골드 +1</p>

    <p class="info">
        가격: <b id="price">50</b> Gold
    </p>

    <button id="buyButton">업그레이드 구매</button>

    <p class="info" id="message">
        스페이스바를 눌러 골드를 모아보세요!
    </p>
</div>

<script>
async function update(action) {
    const response = await fetch("/" + action, {
        method: "POST"
    });

    const data = await response.json();

    document.getElementById("gold").textContent = data.gold;
    document.getElementById("power").textContent = data.power;
    document.getElementById("price").textContent = data.price;

    document.getElementById("message").textContent = data.message;
}

document.addEventListener("keydown", function(event) {
    if (event.code === "Space" && !event.repeat) {
        event.preventDefault();
        update("click");
    }
});

document.getElementById("clickButton").onclick = function() {
    update("click");
};

document.getElementById("buyButton").onclick = function() {
    update("buy");
};
</script>
</body>
</html>
"""


def get_data():
    if "gold" not in session:
        session["gold"] = 0
        session["power"] = 1
        session["price"] = 50

    return session


@app.route("/")
def home():
    get_data()
    return render_template_string(HTML)


@app.route("/click", methods=["POST"])
def click():
    data = get_data()

    data["gold"] += data["power"]

    session.modified = True

    return jsonify(
        gold=data["gold"],
        power=data["power"],
        price=data["price"],
        message=f"+{data['power']} Gold 획득!"
    )


@app.route("/buy", methods=["POST"])
def buy():
    data = get_data()

    if data["gold"] < data["price"]:
        message = "골드가 부족합니다!"

    else:
        data["gold"] -= data["price"]
        data["power"] += 1

        # 가격 상승 확률
        chance = random.random()

        if chance < 0.50:
            multiplier = 1.5
            result = "1.5배 상승!"

        elif chance < 0.95:
            multiplier = 2.0
            result = "2배 상승!"

        else:
            multiplier = 1.1
            result = "1.1배 상승!"

        # 일반적인 반올림 (소수점 .5는 올림)
        data["price"] = math.floor(
            data["price"] * multiplier + 0.5
        )

        message = f"업그레이드 성공! 가격 {result}"

    session.modified = True

    return jsonify(
        gold=data["gold"],
        power=data["power"],
        price=data["price"],
        message=message
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
    
