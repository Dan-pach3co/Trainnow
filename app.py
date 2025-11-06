from flask import Flask, render_template, request, redirect, url_for, flash, session
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
import certifi
import os # para la clave secreta

app = Flask(__name__)

# --- Configuración ---
# Es CRUCIAL para la seguridad de las sesiones.
app.secret_key = os.urandom(24)

# --- Conexión a MongoDB ---
# Reemplaza la URI con tu cadena de conexión de MongoDB Atlas
MONGO_URI = "mongodb+srv://yennisabogal02:TrainNow@cluster0.2csrn6c.mongodb.net/trainnow_db?retryWrites=true&w=majority"

client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())

db = client.get_database('trainnow_db') # Puedes nombrar tu base de datos
users_collection = db.users

# --- Rutas ---

@app.route('/')
def home():
    # Si el usuario ya está en sesión, llévalo al dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    # Si no, a la página de registro
    return redirect(url_for('register'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role') # 'usuario' o 'proveedor'

        # Verificar si el email ya existe
        existing_user = users_collection.find_one({'email': email})
        if existing_user:
            flash('Este correo electrónico ya está registrado.')
            return redirect(url_for('register'))

        # Hashear la contraseña por seguridad
        hashed_password = generate_password_hash(password)

        # Insertar el nuevo usuario en la base de datos
        users_collection.insert_one({
            'email': email,
            'password': hashed_password,
            'role': role
        })

        flash('¡Registro exitoso! Por favor, inicia sesión.')
        return redirect(url_for('login'))
        
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Buscar al usuario en la base de datos
        user = users_collection.find_one({'email': email})

        # Verificar si el usuario existe y la contraseña es correcta
        if user and check_password_hash(user['password'], password):
            # Guardar información del usuario en la sesión
            session['user_id'] = str(user['_id'])
            session['user_email'] = user['email']
            session['user_role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            flash('Correo o contraseña incorrectos. Por favor, inténtalo de nuevo.')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    # Proteger la ruta: si el usuario no está en sesión, redirigir a login
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Crear un objeto de usuario para pasar a la plantilla
    user_info = {
        'email': session['user_email'],
        'role': session['user_role']
    }
    
    return render_template('dashboard.html', user=user_info)


@app.route('/logout')
def logout():
    # Limpiar la sesión
    session.clear()
    flash('Has cerrado la sesión.')
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)