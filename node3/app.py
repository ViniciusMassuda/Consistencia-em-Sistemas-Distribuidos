from flask import Flask, jsonify
import requests
import threading
import time
import os

app = Flask(__name__)

counter = 0
version = 0

NODE_NAME = os.getenv("NODE_NAME")

DELAY = 8

PEERS = [
    "http://node1:5000",
    "http://node2:5000",
    "http://node3:5000"
]


def replicate(counter_value, version_value):

    time.sleep(DELAY)

    for peer in PEERS:

        if NODE_NAME in peer:
            continue

        try:
            requests.post(
                peer + "/replica",
                json={
                    "counter": counter_value,
                    "version": version_value
                },
                timeout=2
            )
        except:
            pass


@app.route("/increment", methods=["POST"])
def increment():

    global counter
    global version

    counter += 1
    version += 1

    threading.Thread(
        target=replicate,
        args=(counter, version)
    ).start()

    return jsonify({
        "counter": counter,
        "version": version,
        "node": NODE_NAME
    })


@app.route("/replica", methods=["POST"])
def replica():

    global counter
    global version

    from flask import request

    data = request.json

    if data["version"] > version:
        counter = data["counter"]
        version = data["version"]

    return jsonify({"status": "ok"})


@app.route("/value")
def value():

    return jsonify({
        "counter": counter,
        "version": version,
        "node": NODE_NAME
    })


app.run(
    host="0.0.0.0",
    port=5000
)
