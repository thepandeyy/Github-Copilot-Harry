# Import necessary libraries
from flask import Flask, render_template, request, send_file  # Flask web framework components
import os  # For file and directory operations
from PyPDF2 import PdfMerger  # For merging PDF files
from werkzeug.utils import secure_filename  # For securing filenames

# Initialize Flask application
app = Flask(__name__)
# Configure upload folder path
app.config['UPLOAD_FOLDER'] = 'uploads'
# Set maximum file size limit to 16MB for uploads
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create uploads folder if it doesn't exist
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

@app.route('/', methods=['GET', 'POST'])  # Define route for both GET and POST methods
def index():
    # Handle POST request (when files are uploaded)
    if request.method == 'POST':
        # Check if files were actually sent in the request
        if 'files[]' not in request.files:
            return 'No files uploaded', 400

        # Get list of all uploaded files
        files = request.files.getlist('files[]')
        # Check if files list is empty or first file has no name
        if not files or files[0].filename == '':
            return 'No files selected', 400

        # Create a PDF merger object to combine PDFs
        merger = PdfMerger()

        # Process each uploaded file
        for file in files:
            # Check if file exists and has .pdf extension
            if file and file.filename.lower().endswith('.pdf'):
                # Secure the filename to prevent security issues
                filename = secure_filename(file.filename)
                # Create full file path
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                # Save the uploaded file temporarily
                file.save(filepath)
                # Add the PDF to the merger
                merger.append(filepath)

        # Save the final merged PDF
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], 'merged.pdf')
        merger.write(output_path)
        merger.close()

        # Clean up: remove individual PDF files after merging
        for file in files:
            if file and file.filename.lower().endswith('.pdf'):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                os.remove(filepath)

        # Send the merged PDF file to the user for download
        return send_file(output_path, as_attachment=True, download_name='merged.pdf')

    # For GET requests, display the upload form
    return render_template('index.html')

# Run the Flask application if this file is executed directly
if __name__ == '__main__':
    app.run(debug=True)  # Run in debug mode for development
