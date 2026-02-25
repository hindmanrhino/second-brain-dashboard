
from flask import Flask, render_template, request, jsonify
import os
import json
import datetime
from collections import defaultdict
import glob

app = Flask(__name__)

WORKSPACE = '/Users/hindmanrhino/.openclaw/workspace'
TRANSCRIPT_DIR = WORKSPACE  # assuming transcripts are directly in workspace

def load_transcripts():
    transcripts = defaultdict(list)
    for file in glob.glob(os.path.join(TRANSCRIPT_DIR, '*.jsonl')):
        with open(file, 'r') as f:
            for line in f:
                msg = json.loads(line)
                timestamp = msg.get('timestamp')  # assume each msg has timestamp
                if timestamp:
                    date = datetime.datetime.fromisoformat(timestamp).date()
                    transcripts[date].append(msg)
    return transcripts

transcripts = load_transcripts()

@app.route('/')
def index():
    dates = sorted(transcripts.keys(), reverse=True)
    return render_template('index.html', dates=dates)

@app.route('/conversation/<date_str>')
def conversation(date_str):
    date = datetime.date.fromisoformat(date_str)
    msgs = transcripts.get(date, [])
    return jsonify(msgs)

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    results = []
    for date, msgs in transcripts.items():
        for msg in msgs:
            if query in str(msg).lower():
                results.append({'date': str(date), 'msg': msg})
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True)
