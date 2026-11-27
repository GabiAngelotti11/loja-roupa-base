import os

from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, url_for, request, flash
from flask_wtf.csrf import CSRFProtect  

from db import execute_one, execute_query, execute_insert

from mysql.connector import Error

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')

# Liga a proteção CSRF: todo formulário POST do sistema vai precisar do token
CSRFProtect(app)


# ==============================================================================
# PÁGINAS PRINCIPAIS
# ==============================================================================

@app.route('/')
def index():
    # A raiz não mostra nada: só leva para a tela de login
    return redirect(url_for('login'))


@app.route('/login')
def login():
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    # Conta as linhas de cada tabela para os cartões da Home
    perfis = execute_one('SELECT COUNT(*) AS total FROM perfis')
    usuarios = execute_one('SELECT COUNT(*) AS total FROM usuarios')
    produtos = execute_one('SELECT COUNT(*) AS total FROM produtos')

    return render_template('dashboard.html', titulo='Sistema de Gestão',
                           total_perfis=perfis['total'],
                           total_usuarios=usuarios['total'],
                           total_produtos=produtos['total'])


# ==============================================================================
# TELAS DE ERROS
# ==============================================================================

@app.errorhandler(404)
def pagina_nao_encontrada(erro):
    return render_template('404.html'), 404


@app.errorhandler(500)
def erro_no_servidor(erro):
    return render_template('500.html'), 500


# ==============================================================================
# Perfil
# ==============================================================================

@app.route('/perfis')
def listar_perfis():
    # Busca a lista de perfis na tabela do banco
    perfis = execute_query(
        'SELECT id_perfil, nome, descricao, criado_em FROM perfis ORDER BY nome',
        fetch=True,
    )

    return render_template('perfis/perfis_lista.html', titulo='Perfis', perfis=perfis)


@app.route('/perfis/inserir', methods=['GET', 'POST'])
def inserir_perfil():

    nome = ''
    descricao = ''

    if request.method == 'POST':
        nome = request.form.get('nome',).strip()
        descricao = request.form.get('descricao',).strip()

        try:
            novo_id = execute_insert(
            'INSERT INTO perfis (nome, descricao) VALUES(%s,%s)',
            (nome,descricao)
        )
            flash(f'Perfil {nome} cadastrar com ID: {novo_id}', 'sucess')
            return redirect(url_for('listar_perfis'))

        except Error as erro:
            if erro.errno == 1062:
                flash('Já existe um perfil com este nome', 'danger')
            else:
                raise

        
        print(request.method)

        return redirect(url_for('listar_perfis'))
    
    return render_template('perfis/perfil_form.html', acao='inserir', nome=nome, descricao=descricao)

@app.route('/perfis/<int:id_perfil>/editar', methods=['GET', 'POST'])
def editar_perfil(id_perfil):
    # Buscar os dados com o ID que veio na rota
    perfil = execute_one('SELECT id_perfil, nome, descricao FROM perfis WHERE id_perfil = %s',
    (id_perfil,),
    )
    
    if perfil is None:
        abort(404)

    nome = perfil['nome']
    descricao = perfil['descricao']

    if request.method == 'POST':
        nome = request.form.get('nome').strip()
        descricao = request.form.get('descricao').strip()

        try:
            execute_query(
                '''UPDATE perfis SET
                nome = %s,
                descricao = %s
                WHERE id_perfil = %s
                ''',
                (nome, descricao, id_perfil)
            )
            return redirect(url_for('listar_perfis'))
        
        except Error as erro:
            if erro.errno == 1062:
                flash('Já existe um perfil com este nome', 'danger')
            else:
                raise

    return render_template('perfis/perfil_form.html', acao='editar', id_perfil=id_perfil, nome=nome, descricao=descricao)

@app.route('/perfis/<int:id_perfil>/excluir', methods=['POST'])
def excluir_perfil(id_perfil):
 # Buscar os dados com o ID que veio na rota
    perfil = execute_one('SELECT id_perfil, nome, descricao FROM perfis WHERE id_perfil = %s',
    (id_perfil,),
    )
    if perfil is None:
        abort(404)

    try:
        execute_query('DELETE FROM perfis WHERE id_perfil = %s',(id_perfil,))
        flash(f'O perfil {perfil["nome"]} foi excluido!', 'danger')

    except Error as erro:
        if erro.errno == 1451:
            flash('PERFIL NÃO PODE SER EXCLUIDO!', 'danger')
        else:
            raise
    return redirect(url_for('listar_perfis'))
























if __name__ == '__main__':
    app.run(debug=True)
