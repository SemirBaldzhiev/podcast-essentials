import json

import nltk
from nltk.tokenize import sent_tokenize

import re

from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.summarizers.text_rank import TextRankSummarizer

from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter, JSONFormatter

def setup_summarizer_deps():
    try:
        nltk.data.find('tokenizers/punkt')
        nltk.download('stopwords')
    except LookupError:
        nltk.download('punkt')
        nltk.download('punkt_tab')

import requests

def get_video_metadata(video_url):
    oembed_url = f"https://www.youtube.com/oembed?url={video_url}&format=json"
    
    try:
        response = requests.get(oembed_url)
        if response.status_code == 200:
            data = response.json()
            return {
                "title": data.get("title", "Unknown Title"),
                "author": data.get("author_name", "Unknown Channel"),
                "thumbnail": data.get("thumbnail_url", ""),
                "url": video_url
            }
    except Exception as e:
        print(f"Error fetching metadata: {e}")

def get_video_id(url):
    try:
        query = urlparse(url).query
        return parse_qs(query)["v"][0]
    except:
        return None

def seconds_to_time(seconds):
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"

def find_timestamp(summary_sentence, raw_transcript):
    target = summary_sentence.lower().strip()
    
    for item in raw_transcript:
        segment = item['text'].lower().strip()
        
        if len(segment) > 5 and segment in target:
            return int(item['start'])
    return 0

def get_transcript(video_id):
    try:
        ytt_api = YouTubeTranscriptApi()

        transcript_list = ytt_api.list(video_id, cookies="cookies.txt")        
        transcript = transcript_list.find_transcript(['en', 'en-US', 'en-GB'])
        return transcript.fetch(video_id)
    except Exception as e:
        raise Exception(f"Error fetching transcript: {e}")

def preprocess_transcript(transcript):
    text_transcript = transcript.replace('>>', '')
    text_transcript = re.sub(r'\[.*?\]', '', text_transcript)
    text_transcript = " ".join(text_transcript.split())
    
    return text_transcript

# This is a working aproach but for long transcripts takes too much time.
# That's why i embeded it into the other aproach with chunking of the transcript
# text if the number of sentences is above some threshold
def generate_summary(transcript, sentence_count, json_transcript=None):
    
    parser = PlaintextParser.from_string(transcript, Tokenizer("english")) 
    summarizer = TextRankSummarizer()
    summary = summarizer(parser.document, sentence_count)    
    
    final_summary = []
    time_str = "N/A"
    timestamp = 0
    for sentence in summary:
        if json_transcript:
            timestamp = find_timestamp(str(sentence), json_transcript)
            time_str = seconds_to_time(timestamp)
        
        final_summary.append({
            "text": str(sentence),
            "time": time_str,
            "seconds": timestamp
        })
    
    if json_transcript:
        final_summary.sort(key=lambda x: x["seconds"])
    
    return final_summary

def generate_summary_with_chunking(transcript, sentence_count, json_transcript=None):
    sentences = sent_tokenize(transcript)
    total_sentences = len(sentences)

    CHUNK_THRESHOLD = 1000 
    CHUNK_SIZE = 500 
        
    summary_sentences = []

    if total_sentences < CHUNK_THRESHOLD:
        parser = PlaintextParser.from_string(transcript, Tokenizer("english"))
        summarizer = TextRankSummarizer()
        summary_sentences = summarizer(parser.document, sentence_count)
    else:
        num_chunks = (total_sentences // CHUNK_SIZE) + 1
        sentences_per_chunk = max(2, sentence_count // num_chunks)
        
        for i in range(0, total_sentences, CHUNK_SIZE):
            chunk = " ".join(sentences[i : i + CHUNK_SIZE])
    
            parser = PlaintextParser.from_string(chunk, Tokenizer("english"))
            summarizer = TextRankSummarizer()
            
            chunk_summary = summarizer(parser.document, sentences_per_chunk)
            summary_sentences.extend(chunk_summary)

    final_summary = []
    time_str = "N/A"
    timestamp = 0
    for sentence in summary_sentences:
        if json_transcript:
            timestamp = find_timestamp(str(sentence), json_transcript)
            time_str = seconds_to_time(timestamp)
        
        final_summary.append({
            "text": str(sentence),
            "time": time_str,
            "seconds": timestamp
        })
    
    if json_transcript:
        final_summary.sort(key=lambda x: x["seconds"])

    return final_summary[:sentence_count]

def get_summary_from_url(url, sentence_count):
    vid_id = get_video_id(url)

    if vid_id:
        try:
            data = get_transcript(vid_id)
            
            text_formatter = TextFormatter()
            json_formatter = JSONFormatter()
            
            text_transcript = text_formatter.format_transcript(data)
            text_json_transcript = json_formatter.format_transcript(data, indent = 2)
            json_transcript = json.loads(text_json_transcript)
                        
            processed_transcript = preprocess_transcript(text_transcript)
            
            result_summary = generate_summary_with_chunking(processed_transcript, sentence_count, json_transcript)
            
            return result_summary, text_transcript

        except Exception as e:
            print(f"Error: {e}")
    else:
        print("Invalid URL")

def get_summary_from_file(uploaded_file, sentence_count):
    if uploaded_file is not None:
        try:
            text_content = uploaded_file.getvalue().decode("utf-8")
        except Exception as e:
            print(f"Error decoding file: {e}")
        
        processed_text = preprocess_transcript(text_content)
        
        summary_data = generate_summary_with_chunking(processed_text, sentence_count, json_transcript=None)
        
        return summary_data


if __name__ == "__main__":
    result_summary = get_summary_from_url("https://www.youtube.com/watch?v=_bBRVNkAfkQ", sentence_count=10)
    
    for rs in result_summary:
        print(f"{rs["time"]} - {rs["text"]}")
    
    
    
    