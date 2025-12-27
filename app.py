from flask import Flask, render_template, request
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    TooManyRequests
)
import datetime
import re
import xml.etree.ElementTree as ET

from generate_timestamp import evaluate_timestamps

app = Flask(__name__)


def extract_video_id(url_or_id):
    if len(url_or_id) == 11:
        return url_or_id
    match = re.search(r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})", url_or_id)
    return match.group(1) if match else None


def format_time(seconds):
    return str(datetime.timedelta(seconds=int(seconds)))


def get_transcript_lines(video_id):
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

        transcript = None

       
        try:
            transcript = transcript_list.find_manually_created_transcript(["en"])
        except:
            pass

        
        if transcript is None:
            try:
                transcript = transcript_list.find_generated_transcript(["en"])
            except:
                pass

       
        if transcript is None:
            try:
                transcript = transcript_list.find_generated_transcript(["hi"])
                transcript = transcript.translate("en")
            except:
                pass

        if transcript is None:
            raise Exception(
                "❌ Transcript not available or blocked by YouTube for this video."
            )

        transcript_data = transcript.fetch()

        lines = []
        for entry in transcript_data:
            clean_text = entry["text"].replace("\n", " ")
            timestamp = format_time(entry["start"])
            lines.append(f"{timestamp} - {clean_text}")

        return lines

    except (ET.ParseError, ValueError):
        raise Exception("❌ YouTube blocked transcript access for this video.")
    except TranscriptsDisabled:
        raise Exception("❌ Transcripts are disabled for this video.")
    except NoTranscriptFound:
        raise Exception("❌ No transcript found for this video.")
    except TooManyRequests:
        raise Exception("⏳ YouTube rate limit reached. Try again later.")


def clean_list_output(output):
    lines = output.strip().split("\n")
    return [line.strip() for line in lines if line.strip()]



@app.route("/", methods=["GET", "POST"])
def index():
    timestamps = []
    error = ""

    if request.method == "POST":
        url = request.form.get("youtube_url")
        video_id = extract_video_id(url)

        if not video_id:
            error = "Invalid YouTube URL."
        else:
            try:
                captions = get_transcript_lines(video_id)

                # 🔥 Gemini is called HERE
                raw_output = evaluate_timestamps(captions)

                timestamps = clean_list_output(raw_output)
            except Exception as e:
                error = str(e)

    return render_template("index.html", timestamps=timestamps, error=error)


if __name__ == "__main__":
    app.run(debug=True)
