from flask import Flask, send_from_directory, jsonify, request, redirect, url_for, render_template_string
from flask_sqlalchemy import SQLAlchemy
import os
from werkzeug.utils import secure_filename
from flask_cors import CORS

# Inicializa o Flask
app = Flask(__name__)
# Configura o CORS para permitir requisições do front-end
CORS(app)

# --- Configurações ---
app.config['SECRET_KEY'] = 'uma_chave_secreta_facil_por_enquanto'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# A pasta de uploads das músicas
UPLOAD_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), 'uploads'))
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Inicializa o banco de dados
db = SQLAlchemy(app)

# --- Definição do Modelo de Dados ---
class Album(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    ano = db.Column(db.Integer)
    musicas = db.relationship('Musica', backref='album', lazy=True, cascade='all, delete-orphan')

class Musica(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    artista = db.Column(db.String(100), nullable=False)
    arquivo = db.Column(db.String(255), nullable=False)
    album_id = db.Column(db.Integer, db.ForeignKey('album.id'), nullable=True)

# --- Rotas para o Front-end ---
@app.route('/')
def home():
    return send_from_directory('../frontend/public', 'index.html')

@app.route('/album.html')
def album_page():
    return send_from_directory('../frontend/public', 'album.html')

@app.route('/styles/<path:filename>')
def serve_styles(filename):
    return send_from_directory('../frontend/styles', filename)

@app.route('/scripts/<path:filename>')
def serve_scripts(filename):
    return send_from_directory('../frontend/scripts', filename)

@app.route('/assets/<path:filename>')
def serve_assets(filename):
    return send_from_directory('../frontend/public/assets', filename)

# --- Rota da API Dinâmica ---
@app.route('/api/tracks')
def get_tracks():
    musicas = Musica.query.all()
    tracks_data = []
    for musica in musicas:
        tracks_data.append({
            "id": musica.id,
            "title": musica.titulo,
            "artist": musica.artista,
            "file": f"/audio/{musica.arquivo}",
            "cover": "/assets/classic-logo.png"
        })
    return jsonify({"tracks": tracks_data})

# Rota para servir os arquivos de áudio
@app.route('/audio/<path:filename>')
def serve_audio(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


# --- Painel de Administração Simples ---
@app.route('/admin/')
def admin_page():
    musicas = Musica.query.all()
    
    html_content = """
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <title>Painel de Administração</title>
        <style>
            body { background-color: #121212; color: #ffffff; font-family: sans-serif; padding: 20px;}
            .container { max-width: 800px; margin: auto; }
            h2 { color: #4CAF50; text-align: center; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; }
            th, td { padding: 12px; border: 1px solid #333; text-align: left; }
            th { background-color: #1c1c1c; }
            tr:hover { background-color: #2a2a2a; }
            .action-buttons a { color: #4CAF50; text-decoration: none; margin-right: 10px; }
            .action-buttons a:hover { text-decoration: underline; }
            .form-upload { margin-top: 40px; text-align: center; }
            .form-upload input[type="text"] { padding: 8px; margin-bottom: 10px; width: 250px; }
            .form-upload input[type="file"] { margin-bottom: 10px; }
            .form-upload input[type="submit"] { background-color: #4CAF50; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Músicas Cadastradas</h2>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Título</th>
                        <th>Artista</th>
                        <th>Ações</th>
                    </tr>
                </thead>
                <tbody>
                    {% for musica in musicas %}
                    <tr>
                        <td>{{ musica.id }}</td>
                        <td>{{ musica.titulo }}</td>
                        <td>{{ musica.artista }}</td>
                        <td class="action-buttons">
                            <a href="{{ url_for('edit_page', musica_id=musica.id) }}">Editar</a>
                            <a href="{{ url_for('delete_music', musica_id=musica.id) }}" onclick="return confirm('Tem certeza que deseja excluir esta música?');">Excluir</a>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
            
            <div class="form-upload">
                <h2>Adicionar Nova Música</h2>
                <form method="post" action="{{ url_for('upload_file') }}" enctype="multipart/form-data">
                    <input type="text" name="title" placeholder="Título da Música" required><br>
                    <input type="text" name="artist" placeholder="Artista" required><br>
                    <input type="file" name="file" required><br>
                    <input type="submit" value="Upload">
                </form>
            </div>
        </div>
    </body>
    </html>
    """
    return render_template_string(html_content, musicas=musicas)

@app.route('/upload', methods=['POST'])
def upload_file():
    title = request.form['title']
    artist = request.form['artist']
    file = request.files['file']

    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        nova_musica = Musica(titulo=title, artista=artist, arquivo=filename, album_id=1)
        db.session.add(nova_musica)
        db.session.commit()
        
        return redirect(url_for('admin_page'))
    
    return 'Erro no upload'

@app.route('/delete/<int:musica_id>')
def delete_music(musica_id):
    musica = Musica.query.get_or_404(musica_id)
    if os.path.exists(os.path.join(app.config['UPLOAD_FOLDER'], musica.arquivo)):
        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], musica.arquivo))
    db.session.delete(musica)
    db.session.commit()
    return redirect(url_for('admin_page'))

@app.route('/edit/<int:musica_id>', methods=['GET', 'POST'])
def edit_page(musica_id):
    musica = Musica.query.get_or_404(musica_id)
    
    if request.method == 'POST':
        musica.titulo = request.form['title']
        musica.artista = request.form['artist']
        db.session.commit()
        return redirect(url_for('admin_page'))
    
    html_content = """
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <title>Editar Música</title>
        <style>
            body { background-color: #121212; color: #ffffff; font-family: sans-serif; text-align: center; padding-top: 50px;}
            form { display: inline-block; padding: 20px; background-color: #1c1c1c; border-radius: 8px; box-shadow: 0 4px 8px rgba(0, 0, 0, 0.5); }
            input[type="text"] { width: 200px; padding: 8px; margin-bottom: 10px; }
            input[type="submit"] { background-color: #4CAF50; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; }
            h2 { color: #4CAF50; }
        </style>
    </head>
    <body>
        <h2>Editar Música</h2>
        <form method="post">
            <input type="text" name="title" value="{{ musica.titulo }}" required><br><br>
            <input type="text" name="artist" value="{{ musica.artista }}" required><br><br>
            <input type="submit" value="Salvar">
        </form>
        <br>
        <a href="{{ url_for('admin_page') }}">Voltar para o Painel</a>
    </body>
    </html>
    """
    return render_template_string(html_content, musica=musica)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)