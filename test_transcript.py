from youtube_transcript_api import YouTubeTranscriptApi

video_id = "aircAruvnKk"

transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
transcript = transcript_list.find_manually_created_transcript(["en"])
data = transcript.fetch()

print("Lines:", len(data))
print(data[:5])
