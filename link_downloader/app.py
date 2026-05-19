from flask import Flask, render_template, request, send_file, after_this_request
import yt_dlp
import os
import uuid
import shutil

app = Flask(__name__)

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/download", methods=["POST"])
def download():
    url = request.form.get("url")
    file_type = request.form.get("type")

    file_id = str(uuid.uuid4())
    temp_dir = os.path.join(DOWNLOAD_DIR, file_id)
    os.makedirs(temp_dir, exist_ok=True)

    if file_type == "mp3":
        output_template = os.path.join(temp_dir, "%(title)s.%(ext)s")

        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": output_template,
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        final_file = None
        for file in os.listdir(temp_dir):
            if file.endswith(".mp3"):
                final_file = os.path.join(temp_dir, file)
                break

    else:
        output_template = os.path.join(temp_dir, "%(title)s.%(ext)s")

        ydl_opts = {
            "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4",
            "outtmpl": output_template,
            "merge_output_format": "mp4",
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        final_file = None
        for file in os.listdir(temp_dir):
            if file.endswith(".mp4"):
                final_file = os.path.join(temp_dir, file)
                break

    if final_file is None:
        shutil.rmtree(temp_dir, ignore_errors=True)
        return "파일 생성 실패", 500

    @after_this_request
    def cleanup(response):
        try:
            shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception as e:
            print("삭제 실패:", e)
        return response

    return send_file(final_file, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)