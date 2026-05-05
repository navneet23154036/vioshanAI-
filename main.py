 
from flask import Flask, render_template, request, redirect
import uuid
from werkzeug.utils import secure_filename
import os
from generate_process import create_reel
from PIL import Image

UPLOAD_FOLDER = 'user_uploads'
REEL_FOLDER = 'static/reels'
SONG_FOLDER = 'static/songs'

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REEL_FOLDER, exist_ok=True)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/create", methods=["GET", "POST"])
def create():
    myid = str(uuid.uuid4())

    if request.method == "POST":
        rec_id = request.form.get("uuid")
        song = request.form.get("song")
        desc = request.form.get("desc", "").strip()
        folder_path = os.path.join(UPLOAD_FOLDER, rec_id)
        os.makedirs(folder_path, exist_ok=True)

        image_list = []

        # 1. Process and Convert Uploads
        for key in request.files:
            file = request.files[key]
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                temp_path = os.path.join(folder_path, filename)
                file.save(temp_path)

                try:
                    img = Image.open(temp_path)
                    img = img.convert("RGB")
                    
                    # Force conversion to .jpg for FFmpeg consistency
                    new_filename = f"{os.path.splitext(filename)[0]}.jpg"
                    new_path = os.path.join(folder_path, new_filename)
                    
                    img.save(new_path, "JPEG", quality=95)
                    image_list.append(new_filename)

                    if not filename.lower().endswith(".jpg"):
                        os.remove(temp_path)
                except Exception as e:
                    print(f"Error converting {filename}: {e}")

        # 2. Numerical Sort (1, 2, 3... 10)
        image_list.sort(key=lambda x: int(''.join(filter(str.isdigit, x)) or 0))

        # 3. Create input.txt for FFmpeg
        input_txt_path = os.path.join(folder_path, "input.txt")
        with open(input_txt_path, "w") as f:
            for img in image_list:
                full_path = os.path.abspath(os.path.join(folder_path, img)).replace("\\", "/")
                f.write(f"file '{full_path}'\n")
                f.write("duration 3\n")
            
            # The last file must be repeated without a duration to finalize the sequence
            if image_list:
                last_img = os.path.abspath(os.path.join(folder_path, image_list[-1])).replace("\\", "/")
                f.write(f"file '{last_img}'\n")

        song_path = os.path.join(SONG_FOLDER, song)
        
        # Pass the count of images to the generator
        create_reel(rec_id, song_path, desc, len(image_list))

        return redirect("/gallery")

    songs = os.listdir(SONG_FOLDER) if os.path.exists(SONG_FOLDER) else []
    return render_template("create.html", myid=myid, songs=songs)

@app.route("/gallery")
def gallery():
    reels = os.listdir(REEL_FOLDER) if os.path.exists(REEL_FOLDER) else []
    return render_template("gallery.html", reels=reels)

if __name__ == "__main__":
    app.run(debug=True)