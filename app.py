from flask import Flask, render_template, request, redirect, session, url_for, flash, send_file
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from fpdf import FPDF
import os
import io

app = Flask(__name__)
app.secret_key = 'vidaplus_2026_full_access'

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, email TEXT UNIQUE, senha TEXT, perfil TEXT)')
    cursor.execute('CREATE TABLE IF NOT EXISTS pacientes (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, cpf TEXT UNIQUE, telefone TEXT, historico TEXT, unidade TEXT)')
    cursor.execute('CREATE TABLE IF NOT EXISTS medicos (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, crm TEXT, especialidade TEXT, agenda TEXT)')
    cursor.execute('CREATE TABLE IF NOT EXISTS unidades (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, localizacao TEXT)')
    cursor.execute('''CREATE TABLE IF NOT EXISTS atendimentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT, paciente TEXT, medico TEXT, data TEXT, 
        tipo TEXT, observacao TEXT, prescricao TEXT, atestado_dias TEXT, link_video TEXT, status TEXT)''')

    if not cursor.execute('SELECT * FROM usuarios WHERE email = ?', ('admin@vidaplus.com',)).fetchone():
        cursor.execute("INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?,?,?,?)", 
                    ('Administrador', 'admin@vidaplus.com', generate_password_hash('admin123'), 'administrador'))
    conn.commit()
    conn.close()

@app.route('/')
def index():
    if 'usuario' not in session: return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM usuarios WHERE email = ?', (request.form['email'],)).fetchone()
        conn.close()
        if user and check_password_hash(user['senha'], request.form['senha']):
            session['usuario'], session['perfil'] = user['nome'], user['perfil']
            return redirect(url_for('index'))
        flash("Credenciais inválidas!")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/excluir_paciente/<int:id>')
def excluir_paciente(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM pacientes WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('pacientes'))

@app.route('/excluir_medico/<int:id>')
def excluir_medico(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM medicos WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('medicos'))

@app.route('/excluir_unidade/<int:id>')
def excluir_unidade(id):
    if session.get('perfil') != 'administrador': return redirect(url_for('index'))
    conn = get_db_connection()
    conn.execute('DELETE FROM unidades WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/excluir_atendimento/<int:id>')
def excluir_atendimento(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM atendimentos WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('atendimentos'))


@app.route('/pacientes', methods=['GET', 'POST'])
def pacientes():
    if 'usuario' not in session: return redirect(url_for('login'))
    conn = get_db_connection()
    if request.method == 'POST':
        conn.execute('INSERT INTO pacientes (nome, cpf, telefone, historico, unidade) VALUES (?,?,?,?,?)',
                (request.form['nome'], request.form['cpf'], '-', request.form['historico'], request.form['unidade']))
        conn.commit()
    pacientes = conn.execute('SELECT * FROM pacientes').fetchall()
    unidades = conn.execute('SELECT * FROM unidades').fetchall()
    conn.close()
    return render_template('pacientes.html', pacientes=pacientes, unidades=unidades)

@app.route('/medicos', methods=['GET', 'POST'])
def medicos():
    if 'usuario' not in session: return redirect(url_for('login'))
    conn = get_db_connection()
    if request.method == 'POST':
        conn.execute('INSERT INTO medicos (nome, crm, especialidade, agenda) VALUES (?,?,?,?)',
                    (request.form['nome'], request.form['crm'], request.form['especialidade'], request.form['agenda']))
        conn.commit()
    medicos = conn.execute('SELECT * FROM medicos').fetchall()
    conn.close()
    return render_template('medicos.html', medicos=medicos)

@app.route('/atendimentos', methods=['GET', 'POST'])
def atendimentos():
    if 'usuario' not in session: return redirect(url_for('login'))
    conn = get_db_connection()
    if request.method == 'POST':
        link = f"https://meet.jit.si/VidaPlus_{datetime.now().strftime('%H%M%S')}" if request.form['tipo'] == 'Teleconsulta' else ""
        conn.execute('''INSERT INTO atendimentos (paciente, medico, data, tipo, observacao, link_video, status, prescricao, atestado_dias) 
                        VALUES (?,?,?,?,?,?,?,?,?)''', 
                    (request.form['paciente'], request.form['medico'], request.form['data'], 
                    request.form['tipo'], request.form['observacao'], link, 'Agendado', '', '0'))
        conn.commit()
    atendimentos = conn.execute('SELECT * FROM atendimentos').fetchall()
    medicos = conn.execute('SELECT nome, crm FROM medicos').fetchall()
    conn.close()
    return render_template('atendimentos.html', atendimentos=atendimentos, medicos=medicos)

@app.route('/prescrever/<int:id>', methods=['GET', 'POST'])
def prescrever(id):
    if 'usuario' not in session: return redirect(url_for('login'))
    conn = get_db_connection()
    if request.method == 'POST':
        conn.execute('UPDATE atendimentos SET prescricao = ?, atestado_dias = ?, status = ? WHERE id = ?', 
                    (request.form['prescricao'], request.form['atestado_dias'], 'Realizado', id))
        conn.commit()
        return redirect(url_for('atendimentos'))
    atendimento = conn.execute('SELECT * FROM atendimentos WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('prescrever.html', a=atendimento)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if session.get('perfil') != 'administrador': return redirect(url_for('index'))
    conn = get_db_connection()
    if request.method == 'POST' and 'nome_unidade' in request.form:
        conn.execute('INSERT INTO unidades (nome, localizacao) VALUES (?,?)', (request.form['nome_unidade'], request.form['localizacao']))
        conn.commit()
    unidades = conn.execute('SELECT * FROM unidades').fetchall()
    conn.close()
    return render_template('relatorios.html', unidades=unidades)

@app.route('/baixar_receita/<int:id>')
def baixar_receita(id):
    conn = get_db_connection()
    at = conn.execute('SELECT * FROM atendimentos WHERE id = ?', (id,)).fetchone()
    conn.close()
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(190, 10, "RECEITUARIO MEDICO", ln=True, align='C')
    pdf.ln(10)
    pdf.set_font("Arial", size=12)
    pdf.cell(190, 10, f"Paciente: {at['paciente']}", ln=True)
    pdf.cell(190, 10, f"Medico: {at['medico']}", ln=True)
    pdf.ln(5)
    pdf.multi_cell(190, 10, f"Prescricao:\n{at['prescricao']}")
    if at['atestado_dias'] and int(at['atestado_dias']) > 0:
        pdf.ln(10)
        pdf.cell(190, 10, f"ATESTADO: Repouso de {at['atestado_dias']} dias.", ln=True)
    output = io.BytesIO()
    pdf.output(output)
    output.seek(0)
    return send_file(output, as_attachment=True, download_name=f"receita_{at['id']}.pdf", mimetype='application/pdf')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)