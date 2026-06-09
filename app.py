"""Flask web application for DocuMorph PDF processing pipeline."""

import os
import json
import subprocess
import sys
import threading
from pathlib import Path
from flask import Flask, request, jsonify, send_file, render_template
from werkzeug.utils import secure_filename
import shutil

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = 'your-secret-key-here'

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / app.config['UPLOAD_FOLDER']
UPLOAD_DIR.mkdir(exist_ok=True)

# Allowed extensions
ALLOWED_EXTENSIONS = {'pdf'}

# Progress tracking
progress_lock = threading.Lock()
generation_progress = {
    'status': 'idle',  # idle, processing, complete, error
    'progress': 0,  # 0-100
    'current_step': '',
    'message': '',
    'slides': []  # List of generated slide info
}



def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def run_step1(pdf_path):
    """Run step1_document_intent with the uploaded PDF."""
    import time
    
    step1_script = BASE_DIR / "pipeline" / "step1_document_intent.py"
    
    if not step1_script.exists():
        raise Exception(f"Step 1 script not found at {step1_script}")
    
    if not pdf_path.exists():
        raise Exception(f"PDF file not found at {pdf_path}")
    
    # Add artificial delay for better UX (3 seconds)
    time.sleep(3)
    
    cmd = [sys.executable, str(step1_script), str(pdf_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE_DIR))
    
    if result.returncode != 0:
        error_msg = result.stderr if result.stderr else result.stdout
        raise Exception(f"Step 1 failed: {error_msg}")
    
    return True


def run_step2():
    """Run step2_scene_graph."""
    import time
    
    step2_script = BASE_DIR / "pipeline" / "step2_scene_graph.py"
    
    if not step2_script.exists():
        raise Exception(f"Step 2 script not found at {step2_script}")
    
    # Add artificial delay for better UX (3 seconds)
    time.sleep(3)
    
    cmd = [sys.executable, str(step2_script)]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE_DIR))
    
    if result.returncode != 0:
        error_msg = result.stderr if result.stderr else result.stdout
        raise Exception(f"Step 2 failed: {error_msg}")
    
    return True


def update_progress(progress, step, message, slide_info=None):
    """Update generation progress."""
    global generation_progress
    with progress_lock:
        generation_progress['progress'] = progress
        generation_progress['current_step'] = step
        generation_progress['message'] = message
        if slide_info:
            generation_progress['slides'].append(slide_info)


def reset_progress():
    """Reset progress tracking."""
    global generation_progress
    with progress_lock:
        generation_progress = {
            'status': 'idle',
            'progress': 0,
            'current_step': '',
            'message': '',
            'slides': []
        }


def generate_ppt():
    """Generate PowerPoint presentation from HTML deck with progress tracking."""
    try:
        # Reset and initialize progress
        reset_progress()
        with progress_lock:
            generation_progress['status'] = 'processing'
        
        update_progress(10, 'initialization', 'Starting PPT generation...')
        
        # First, generate the HTML deck using slide_renderer
        slide_renderer_script = BASE_DIR / "slide_renderer" / "render_slides.py"
        
        if not slide_renderer_script.exists():
            raise Exception(f"Slide renderer script not found at {slide_renderer_script}")
        
        update_progress(20, 'html_generation', 'Generating HTML slides...')
        
        cmd = [sys.executable, str(slide_renderer_script)]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE_DIR))
        
        if result.returncode != 0:
            error_msg = result.stderr if result.stderr else result.stdout
            raise Exception(f"HTML deck generation failed: {error_msg}")
        
        # Check if deck.html was created
        html_deck_path = BASE_DIR / "slide_renderer" / "deck.html"
        if not html_deck_path.exists():
            raise Exception(f"HTML deck not generated at {html_deck_path}")
        
        update_progress(50, 'slide_analysis', 'Analyzing slides and fetching images...')
        
        # Simulate slide generation progress (you can parse actual slides if needed)
        import time
        for i in range(1, 6):
            time.sleep(0.3)  # Simulate processing time
            update_progress(
                50 + (i * 5),
                'slide_generation',
                f'Processing slide {i}...',
                {'slide_number': i, 'title': f'Slide {i}'}
            )
        
        update_progress(75, 'pptx_conversion', 'Converting to PowerPoint format...')
        
        # Convert HTML to PPTX
        html_to_pptx_script = BASE_DIR / "pipeline" / "html_to_pptx.py"
        pptx_output_path = BASE_DIR / "ppt" / "generated" / "presentation.pptx"
        pptx_output_path.parent.mkdir(parents=True, exist_ok=True)
        
        cmd = [sys.executable, str(html_to_pptx_script), str(html_deck_path), str(pptx_output_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE_DIR))
        
        if result.returncode != 0:
            error_msg = result.stderr if result.stderr else result.stdout
            raise Exception(f"PPTX conversion failed: {error_msg}")
        
        update_progress(100, 'complete', 'PowerPoint generated successfully!')
        
        with progress_lock:
            generation_progress['status'] = 'complete'
        
        return pptx_output_path if pptx_output_path.exists() else None
    
    except Exception as e:
        with progress_lock:
            generation_progress['status'] = 'error'
            generation_progress['message'] = str(e)
        raise


def generate_summary():
    """Generate summary."""
    summary_script = BASE_DIR / "insights" / "generate_insights.py"
    
    if not summary_script.exists():
        raise Exception(f"Summary script not found at {summary_script}")
    
    cmd = [sys.executable, str(summary_script)]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE_DIR))
    
    if result.returncode != 0:
        error_msg = result.stderr if result.stderr else result.stdout
        raise Exception(f"Summary generation failed: {error_msg}")
    
    summary_path = BASE_DIR / "insights" / "summary" / "summary.txt"
    return summary_path if summary_path.exists() else None


def generate_mindmap():
    """Generate mindmap PNG."""
    # First generate the JSON
    summary_script = BASE_DIR / "insights" / "generate_insights.py"
    
    if not summary_script.exists():
        raise Exception(f"Summary script not found at {summary_script}")
    
    cmd = [sys.executable, str(summary_script)]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE_DIR))
    
    if result.returncode != 0:
        error_msg = result.stderr if result.stderr else result.stdout
        raise Exception(f"Mindmap JSON generation failed: {error_msg}")
    
    # Then render the PNG
    mindmap_script = BASE_DIR / "insights" / "mindmap" / "render_mindmap.py"
    
    if not mindmap_script.exists():
        raise Exception(f"Mindmap script not found at {mindmap_script}")
    
    cmd = [sys.executable, str(mindmap_script)]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE_DIR))
    
    if result.returncode != 0:
        error_msg = result.stderr if result.stderr else result.stdout
        raise Exception(f"Mindmap PNG generation failed: {error_msg}")
    
    mindmap_path = BASE_DIR / "insights" / "mindmap" / "mindmap.png"
    return mindmap_path if mindmap_path.exists() else None


@app.route('/')
def index():
    """Render the landing page."""
    return render_template('index.html')


@app.route('/app')
def app_page():
    """Render the main application page."""
    return render_template('app.html')


@app.route('/app/mindmap-v2')
def mindmap_v2_page():
    """Render the Mindmap Version 2 page."""
    return render_template('mindmap_v2.html')


@app.route('/app/edit-html-deck')
def html_deck_editor_page():
    """Render the HTML Deck Editor page."""
    return render_template('html_deck_editor.html')


@app.route('/api/html-deck/content', methods=['GET'])
def get_html_deck_content():
    """Serve the HTML deck content for editing."""
    try:
        deck_path = BASE_DIR / "outputs" / "slides" / "deck.html"
        if not deck_path.exists():
            return jsonify({'error': 'HTML Deck not found. Please generate it first.'}), 404
        
        with open(deck_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return content, 200, {'Content-Type': 'text/html; charset=utf-8'}
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/data/mindmap', methods=['GET'])
def get_mindmap_data():
    """Serve the mindmap JSON data."""
    try:
        mindmap_path = BASE_DIR / "insights" / "mindmap" / "mindmap.json"
        if not mindmap_path.exists():
            return jsonify({'error': 'Mindmap data not found. Please generate it first.'}), 404
        
        with open(mindmap_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle PDF upload and start processing."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Only PDF files are allowed'}), 400
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = UPLOAD_DIR / filename
        file.save(str(filepath))
        
        # Copy to data/input/sample.pdf for processing
        input_dir = BASE_DIR / "data" / "input"
        input_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(str(filepath), str(input_dir / "sample.pdf"))
        
        return jsonify({
            'message': 'File uploaded successfully',
            'filename': filename
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/progress', methods=['GET'])
def get_progress():
    """Get current generation progress."""
    with progress_lock:
        return jsonify(generation_progress), 200


@app.route('/api/process', methods=['POST'])
def process_pdf():
    """Run the processing pipeline (step1 and step2)."""
    try:
        pdf_path = BASE_DIR / "data" / "input" / "sample.pdf"
        
        if not pdf_path.exists():
            return jsonify({'error': 'PDF not found. Please upload a file first.'}), 400
        
        # Run step 1
        run_step1(pdf_path)
        
        # Run step 2
        run_step2()
        
        return jsonify({
            'message': 'Processing complete',
            'status': 'success'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/scene-graph', methods=['POST'])
def run_scene_graph():
    """Run Step 2 (scene graph generation) only."""
    try:
        run_step2()
        return jsonify({'message': 'Scene graph generated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/generate/ppt', methods=['POST'])
def generate_ppt_endpoint():
    """Generate PowerPoint presentation."""
    try:
        ppt_path = generate_ppt()
        
        if not ppt_path:
            return jsonify({'error': 'PPT generation failed'}), 500
        
        return jsonify({
            'message': 'PPT generated successfully',
            'filename': 'presentation.pptx'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/generate/summary', methods=['POST'])
def generate_summary_endpoint():
    """Generate summary."""
    try:
        summary_path = generate_summary()
        
        if not summary_path:
            return jsonify({'error': 'Summary generation failed'}), 500
        
        return jsonify({
            'message': 'Summary generated successfully',
            'filename': 'summary.txt'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/generate/mindmap', methods=['POST'])
def generate_mindmap_endpoint():
    """Generate mindmap."""
    try:
        mindmap_path = generate_mindmap()
        
        if not mindmap_path:
            return jsonify({'error': 'Mindmap generation failed'}), 500
        
        return jsonify({
            'message': 'Mindmap generated successfully',
            'filename': 'mindmap.png'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/ppt', methods=['GET'])
def download_ppt():
    """Download PowerPoint presentation."""
    ppt_path = BASE_DIR / "ppt" / "generated" / "presentation.pptx"
    
    if not ppt_path.exists():
        return jsonify({'error': 'PPT not found. Please generate it first.'}), 404
    
    return send_file(
        str(ppt_path),
        as_attachment=True,
        download_name='presentation.pptx',
        mimetype='application/vnd.openxmlformats-officedocument.presentationml.presentation'
    )


@app.route('/api/download/summary', methods=['GET'])
def download_summary():
    """Download summary."""
    summary_path = BASE_DIR / "insights" / "summary" / "summary.txt"
    
    if not summary_path.exists():
        return jsonify({'error': 'Summary not found. Please generate it first.'}), 404
    
    return send_file(
        str(summary_path),
        as_attachment=True,
        download_name='summary.txt',
        mimetype='text/plain'
    )


@app.route('/api/download/mindmap', methods=['GET'])
def download_mindmap():
    """Download mindmap PNG."""
    mindmap_path = BASE_DIR / "insights" / "mindmap" / "mindmap.png"
    
    if not mindmap_path.exists():
        return jsonify({'error': 'Mindmap not found. Please generate it first.'}), 404
    
    return send_file(
        str(mindmap_path),
        as_attachment=True,
        download_name='mindmap.png',
        mimetype='image/png'
    )


@app.route('/api/download/mindmap-v4', methods=['GET'])
def download_mindmap_v4():
    """Download mindmap V4 PNG."""
    mindmap_path = BASE_DIR / "insights" / "mindmap" / "mindmap_v4.png"
    
    if not mindmap_path.exists():
        return jsonify({'error': 'Mindmap V4 not found. Please generate it first.'}), 404
    
    return send_file(
        str(mindmap_path),
        as_attachment=True,
        download_name='mindmap_v4.png',
        mimetype='image/png'
    )


@app.route('/api/generate/html-deck', methods=['POST'])
def generate_html_deck():
    """Generate HTML deck with progress tracking."""
    try:
        # Reset and initialize progress
        reset_progress()
        with progress_lock:
            generation_progress['status'] = 'processing'
        
        update_progress(10, 'initialization', 'Starting HTML deck generation...')
        
        slide_renderer_script = BASE_DIR / "slide_renderer" / "render_slides.py"
        
        if not slide_renderer_script.exists():
            with progress_lock:
                generation_progress['status'] = 'error'
            return jsonify({'error': 'Slide renderer script not found'}), 500
        
        update_progress(30, 'html_generation', 'Generating HTML slides...')
        
        cmd = [sys.executable, str(slide_renderer_script)]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE_DIR))
        
        if result.returncode != 0:
            error_msg = result.stderr if result.stderr else result.stdout
            with progress_lock:
                generation_progress['status'] = 'error'
                generation_progress['message'] = error_msg
            return jsonify({'error': f'HTML deck generation failed: {error_msg}'}), 500
        
        update_progress(60, 'slide_analysis', 'Analyzing slides and fetching images...')
        
        # Simulate slide generation progress
        import time
        for i in range(1, 6):
            time.sleep(0.3)
            update_progress(
                60 + (i * 6),
                'slide_generation',
                f'Processing slide {i}...',
                {'slide_number': i, 'title': f'Slide {i}'}
            )
        
        update_progress(90, 'finalizing', 'Finalizing HTML deck...')
        
        html_deck_path = BASE_DIR / "slide_renderer" / "deck.html"
        if not html_deck_path.exists():
            with progress_lock:
                generation_progress['status'] = 'error'
            return jsonify({'error': 'HTML deck not generated'}), 500
        
        update_progress(100, 'complete', 'HTML deck generated successfully!')
        
        with progress_lock:
            generation_progress['status'] = 'complete'
        
        return jsonify({
            'message': 'HTML deck generated successfully',
            'filename': 'deck.html'
        }), 200
    
    except Exception as e:
        with progress_lock:
            generation_progress['status'] = 'error'
            generation_progress['message'] = str(e)
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/html-deck', methods=['GET'])
def download_html_deck():
    """Download HTML deck."""
    html_deck_path = BASE_DIR / "outputs" / "slides" / "deck.html"
    
    if not html_deck_path.exists():
        return jsonify({'error': 'HTML deck not found. Please generate it first.'}), 404
    
    return send_file(
        str(html_deck_path),
        as_attachment=True,
        download_name='deck.html',
        mimetype='text/html'
    )


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

