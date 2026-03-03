from flask import Flask, request, render_template, send_file
import os
from pypdf import PdfReader, PdfWriter

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        print("🔄 Menerima request POST")

        # Cek apakah request mengandung file
        print(f"📥 request.files: {request.files}")
        if 'pdf_file' not in request.files:
            return "⚠️ File tidak ditemukan dalam request! Pastikan form memiliki enctype='multipart/form-data'.", 400

        pdf_file = request.files['pdf_file']
        password = request.form.get('password', '')

        if pdf_file.filename == '':
            return "⚠️ Tidak ada file yang diunggah!", 400

        # Simpan file
        file_path = os.path.join(UPLOAD_FOLDER, pdf_file.filename)
        pdf_file.save(file_path)
        print(f"✅ File disimpan: {file_path}")

        try:
            # Buka PDF dan hapus password
            pdf_reader = PdfReader(file_path)
            if pdf_reader.is_encrypted:
                if not pdf_reader.decrypt(password):
                    return "⚠️ Password salah atau PDF tidak bisa didekripsi!", 400
            
            pdf_writer = PdfWriter()
            for page in pdf_reader.pages:
                pdf_writer.add_page(page)

            output_filename = os.path.join(UPLOAD_FOLDER, "unlocked_" + pdf_file.filename)
            with open(output_filename, "wb") as output_file:
                pdf_writer.write(output_file)

            print(f"✅ File unlocked disimpan: {output_filename}")

            return send_file(
                output_filename,
                as_attachment=True,
                download_name= pdf_file.filename
            )
        
        except Exception as e:
            return f"❌ Terjadi kesalahan: {str(e)}", 500
    
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
