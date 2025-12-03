from flask import Flask, request, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select, func  # Adicionamos 'func' para consultas
import os

# ===============================================
# 1. CONFIGURAÇÃO DA APLICAÇÃO E DO BANCO DE DADOS
# ===============================================
app = Flask(__name__)

# Configuração do banco de dados SQLite
base_dir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'usuario.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializa o objeto de banco de dados
db = SQLAlchemy(app)


# ===============================================
# 2. MODELO DE DADOS (A TABELA 'Usuario')
# ===============================================
class Usuario (db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    cargo = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    salario = db.Column(db.String(50), nullable=False)
    cpf = db.Column(db.String(14), unique=True, nullable=False)
    telefone = db.Column(db.String(20), nullable=True)

    def __repr__(self):
        return f'<Usuario {self.nome} | {self.cargo}>'


# ===============================================
# 3. ROTAS DA APLICAÇÃO
# ===============================================

# Função auxiliar para renderizar páginas simples de sucesso/erro
def render_simple_page(titulo, mensagem, tipo='success'):
    """Renderiza uma página simples de sucesso ou erro com link para home/lista."""
    cor = "bg-green-100 text-green-800" if tipo == 'success' else "bg-red-100 text-red-800"
    emoji = "✅" if tipo == 'success' else "❌"

    html = f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{titulo}</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
        <style>body {{ font-family: 'Inter', sans-serif; }}</style>
    </head>
    <body class="min-h-screen flex items-center justify-center bg-gray-50">
        <div class="p-8 max-w-md w-full space-y-4 rounded-lg shadow-lg {cor}">
            <h1 class="text-3xl font-extrabold text-center">{emoji} {titulo}</h1>
            <p class="mt-2 text-center text-lg">{mensagem}</p>
            <div class="flex justify-center space-x-4 pt-4">
                <a href="{url_for('home')}" class="text-white bg-indigo-600 hover:bg-indigo-700 font-medium rounded-lg text-sm px-5 py-2.5 text-center transition duration-150 shadow-md">
                    Novo Cadastro
                </a>
                <a href="{url_for('listar_funcionarios')}" class="text-indigo-600 bg-white border border-indigo-600 hover:bg-indigo-50 font-medium rounded-lg text-sm px-5 py-2.5 text-center transition duration-150 shadow-md">
                    Ver Lista
                </a>
            </div>
        </div>
    </body>
    </html>
    """
    return html


# Função auxiliar para renderizar o formulário de edição pré-preenchido
def render_edit_form(funcionario, erro=None):
    """Gera o HTML do formulário de edição com os dados atuais do funcionário."""

    # Define a cor de fundo e borda para erro, se houver
    alerta_class = "bg-white"
    alerta_div = ""
    if erro:
        alerta_class = "border-2 border-red-500 bg-red-50"
        alerta_div = f"""
        <div class="p-4 mb-4 text-sm text-red-800 rounded-lg bg-red-100 font-medium" role="alert">
            <span class="font-bold">Atenção:</span> {erro}
        </div>
        """

    return f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Editar funcionario ID {funcionario.id}</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
        <style>body {{ font-family: 'Inter', sans-serif; }}</style>
    </head>
    <body class="min-h-screen bg-gray-100 flex items-center justify-center p-4 sm:p-6">
        <div class="w-full max-w-lg bg-white p-8 rounded-2xl shadow-xl space-y-6 {alerta_class}">
            <header class="text-center">
                <h1 class="text-3xl font-extrabold text-gray-900">Editar Funcionário ID {funcionario.id}</h1>
                <p class="mt-1 text-sm text-gray-500">Altere os campos e clique em Salvar para sobrescrever os dados.</p>
            </header>

            {alerta_div}

            <form method="POST" action="{url_for('editar_funcionario', funcionario_id=funcionario.id)}" class="space-y-4">

                <!-- Nome -->
                <div>
                    <label for="nome" class="block text-sm font-medium text-gray-700 mb-1">Nome Completo</label>
                    <input type="text" name="nome" id="nome" required 
                           value="{funcionario.nome}"
                           class="w-full px-4 py-2 border border-gray-300 rounded-xl placeholder-gray-400 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition duration-150">
                </div>

                <!-- Cargo -->
                <div>
                    <label for="cargo" class="block text-sm font-medium text-gray-700 mb-1">Cargo</label>
                    <input type="text" name="cargo" id="cargo" required 
                           value="{funcionario.cargo}"
                           class="w-full px-4 py-2 border border-gray-300 rounded-xl placeholder-gray-400 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition duration-150">
                </div>

                <!-- Email e Salário em linha -->
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                        <label for="email" class="block text-sm font-medium text-gray-700 mb-1">E-mail (Único)</label>
                        <input type="email" name="email" id="email" required 
                               value="{funcionario.email}"
                               class="w-full px-4 py-2 border border-gray-300 rounded-xl placeholder-gray-400 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition duration-150">
                    </div>
                    <div>
                        <label for="salario" class="block text-sm font-medium text-gray-700 mb-1">Salário (R$)</label>
                        <input type="text" name="salario" id="salario" required 
                               value="{funcionario.salario}"
                               class="w-full px-4 py-2 border border-gray-300 rounded-xl placeholder-gray-400 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition duration-150">
                    </div>
                </div>

                <!-- CPF e Telefone em linha -->
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                        <label for="cpf" class="block text-sm font-medium text-gray-700 mb-1">CPF (Único)</label>
                        <input type="text" name="cpf" id="cpf" required 
                               value="{funcionario.cpf}"
                               class="w-full px-4 py-2 border border-gray-300 rounded-xl placeholder-gray-400 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition duration-150"
                               maxlength="14" placeholder="000.000.000-00">
                    </div>
                    <div>
                        <label for="telefone" class="block text-sm font-medium text-gray-700 mb-1">Telefone (Opcional)</label>
                        <input type="tel" name="telefone" id="telefone"
                               value="{funcionario.telefone or ''}"
                               class="w-full px-4 py-2 border border-gray-300 rounded-xl placeholder-gray-400 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition duration-150"
                               placeholder="(99) 99999-9999">
                    </div>
                </div>

                <!-- Botões de Ação -->
                <div class="flex justify-between space-x-3 pt-6">
                    <a href="{url_for('listar_funcionarios')}" 
                       class="flex-1 text-center py-3 px-4 border border-gray-300 rounded-xl shadow-sm text-lg font-semibold text-gray-700 bg-white hover:bg-gray-50 transition duration-150">
                        Cancelar
                    </a>
                    <button type="submit" 
                            class="flex-1 flex justify-center py-3 px-4 border border-transparent rounded-xl shadow-lg text-lg font-semibold text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500 transition duration-150">
                        Salvar Alterações
                    </button>
                </div>
            </form>
        </div>
    </body>
    </html>
    """


# Rota HOME: Exibe o formulário de cadastro
@app.route('/')
def home():
    # Isso renderiza o template HTML (assumindo que ele está na pasta 'templates/cadastro.html')
    # Adicionamos um link para a lista
    return render_template('cadastro.html')


# Rota LISTA: Exibe todos os funcionários e botões de edição
@app.route('/lista')
def listar_funcionarios():
    funcionarios = db.session.execute(select(Usuario)).scalars().all()

    tabela_linhas = ""
    if not funcionarios:
        tabela_linhas = '<tr><td colspan="5" class="px-6 py-4 text-sm text-gray-500 text-center">Nenhum funcionário cadastrado.</td></tr>'
    else:
        for f in funcionarios:
            tabela_linhas += f"""
            <tr class="hover:bg-gray-50">
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{f.id}</td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{f.nome}</td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{f.cargo}</td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{f.cpf}</td>
                <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                 <div class="flex justify-end space-x-3">
                    <a href="{url_for('editar_funcionario', funcionario_id=f.id)}" 
                       class="text-indigo-600 hover:text-indigo-900 font-semibold transition duration-150">
                       Editar
                    </a>
                    <!-- Formulário para Excluir (POST) -->
                        <form method="POST" action="{url_for('excluir_funcionario', funcionario_id=f.id)}" 
                              onsubmit="return confirm('Tem certeza que deseja excluir o funcionário {f.nome}? Esta ação é irreversível.');">
                            <button type="submit" 
                                    class="text-red-600 hover:text-red-900 font-semibold transition duration-150">
                                Excluir
                            </button>
                            </form>
                            </div>
                </td>
            </tr>
            """

    return f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Lista de Funcionários</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
        <style>body {{ font-family: 'Inter', sans-serif; }}</style>
    </head>
    <body class="min-h-screen bg-gray-50 p-8">
        <div class="max-w-4xl mx-auto bg-white p-6 rounded-xl shadow-2xl">
            <div class="flex justify-between items-center mb-6">
                <h1 class="text-3xl font-extrabold text-gray-900">Lista de Funcionários ({len(funcionarios)})</h1>
                <a href="{url_for('home')}" class="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-lg shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 transition duration-150">
                    + Novo Cadastro
                </a>
            </div>

            <div class="overflow-x-auto">
                <table class="min-w-full divide-y divide-gray-200">
                    <thead class="bg-gray-50">
                        <tr>
                            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">ID</th>
                            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Nome</th>
                            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Cargo</th>
                            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">CPF</th>
                            <th scope="col" class="relative px-6 py-3">Ação</th>
                        </tr>
                    </thead>
                    <tbody class="bg-white divide-y divide-gray-200">
                        {tabela_linhas}
                    </tbody>
                </table>
            </div>
        </div>
    </body>
    </html>
    """


# Rota EDITAR/ATUALIZAR: Sobrescreve os dados de um funcionário
@app.route('/editar/<int:funcionario_id>', methods=['GET', 'POST'])
def editar_funcionario(funcionario_id):
    # Tenta buscar o funcionário, ou retorna 404 se não existir
    funcionario = db.get_or_404(Usuario, funcionario_id)

    if request.method == 'POST':
        # 1. Obter dados do formulário
        novo_nome = request.form['nome']
        novo_cargo = request.form['cargo']
        novo_email = request.form['email']
        novo_salario = request.form['salario']
        novo_cpf = request.form['cpf']
        novo_telefone = request.form.get('telefone')

        # ===============================================
        # 2. VERIFICAÇÃO DE UNICIDADE (MELHORIA)
        # Verifica se o novo E-mail ou CPF já existe em OUTRO funcionário (diferente do atual)
        # ===============================================

        # 2a. Checa email
        email_conflito = db.session.execute(
            select(Usuario).filter(
                Usuario.email == novo_email,
                Usuario.id != funcionario_id  # Exclui o próprio funcionário que está sendo editado
            )
        ).scalar_one_or_none()

        if email_conflito:
            erro_msg = f"Erro: O E-mail '{novo_email}' já está a ser usado pelo funcionário ID {email_conflito.id} ({email_conflito.nome}). Por favor, corrija."
            # Renderiza o formulário com a mensagem de erro
            return render_edit_form(funcionario, erro=erro_msg)

        # 2b. Checa CPF
        cpf_conflito = db.session.execute(
            select(Usuario).filter(
                 Usuario.cpf == novo_cpf,
                 Usuario.id != funcionario_id  # Exclui o próprio funcionário que está sendo editado
            )
        ).scalar_one_or_none()

        if cpf_conflito:
            erro_msg = f"Erro: O CPF '{novo_cpf}' já está a ser usado pelo funcionário ID {cpf_conflito.id} ({cpf_conflito.nome}). Por favor, corrija."
            # Renderiza o formulário com a mensagem de erro
            return render_edit_form(funcionario, erro=erro_msg)

        # 3. Atualiza os campos do objeto 'funcionario' com os novos dados
        funcionario.nome = novo_nome
        funcionario.cargo = novo_cargo
        funcionario.email = novo_email
        funcionario.salario = novo_salario
        funcionario.cpf = novo_cpf
        funcionario.telefone = novo_telefone

        try:
            # 4. Commit para salvar as alterações no banco de dados (UPDATE)
            db.session.commit()

            # Redireciona para uma página de sucesso após a atualização
            return render_simple_page("Atualização Realizada",
                                      f"Dados do Funcionário ID {funcionario_id} atualizados com sucesso!",
                                      tipo='success')

        except IntegrityError:
            # Esta exceção é capturada como segurança contra "race conditions"
            db.session.rollback()
            erro_msg = "Erro: Violação de restrição UNIQUE. O E-mail ou CPF foi alterado por outro processo simultaneamente."
            return render_edit_form(funcionario, erro=erro_msg)

        except Exception as e:
            # Trata outros erros
            db.session.rollback()
            erro_msg = f"Erro inesperado ao salvar: {e}. Tente novamente."
            return render_edit_form(funcionario, erro=erro_msg)

    # Se o método for GET, exibe o formulário de edição pré-preenchido
    return render_edit_form(funcionario)


# Rota EXCLUIR: Remove um funcionário
@app.route('/excluir/<int:funcionario_id>', methods=['POST'])
def excluir_funcionario(funcionario_id):
    # 1. Busca o funcionário ou retorna 404
    funcionario = db.get_or_404( Usuario, funcionario_id)

    try:
        # 2. Deleta o objeto da sessão e salva no banco
        db.session.delete(funcionario)
        db.session.commit()

        # 3. Retorna uma página de sucesso
        return render_simple_page("Exclusão Realizada",
                                  f"O Funcionário ID {funcionario_id} ({funcionario.nome}) foi excluído com sucesso!",
                                  tipo='success')

    except Exception as e:
        # 4. Trata erros
        db.session.rollback()
        return render_simple_page("Erro na Exclusão",
                                  f"Não foi possível excluir o funcionário ID {funcionario_id}. Detalhes: {e}",
                                  tipo='error')


# Rota CADASTRAR: Recebe os dados e salva no banco (mantida a lógica de verificação prévia)
@app.route('/cadastrar', methods=['POST'])
def cadastrar_funcionario():
    # Extração dos dados
    nome = request.form['nome']
    cargo = request.form['cargo']
    email = request.form['email']
    salario = request.form['salario']
    cpf = request.form['cpf']
    telefone = request.form.get('telefone')

    # ===============================================
    # CORREÇÃO PARA O ERRO UNIQUE: VERIFICAÇÃO PRÉVIA (MANTIDA)
    # ===============================================

    # 1. Busca por funcionário com o mesmo E-mail
    email_existente = db.session.execute(
        select(Usuario).filter(Usuario.email == email)
    ).scalar_one_or_none()

    # 2. Busca por funcionário com o mesmo CPF
    cpf_existente = db.session.execute(
        select(Usuario).filter(Usuario.cpf == cpf)
    ).scalar_one_or_none()

    # 3. Retorna erro específico se duplicatas forem encontradas ANTES da inserção
    if email_existente and cpf_existente:
        return render_simple_page("Erro de Cadastro", "O E-mail e o CPF fornecidos já estão cadastrados.", tipo='error')
    elif email_existente:
        return render_simple_page("Erro de Cadastro", "O E-mail fornecido já está cadastrado. Por favor, use outro.",
                                  tipo='error')
    elif cpf_existente:
        return render_simple_page("Erro de Cadastro", "O CPF fornecido já está cadastrado. Por favor, use outro.",
                                  tipo='error')

    # Cria a instância do objeto (que será a linha na tabela)
    novo_usuario = Usuario(
        nome=nome,
        cargo=cargo,
        email=email,
        salario=salario,
        cpf=cpf,
        telefone=telefone
    )

    try:
        # SALVA NO BANCO DE DADOS
        db.session.add(novo_usuario)
        db.session.commit()

        # Redireciona para uma página de sucesso após salvar
        return redirect(url_for('sucesso_cadastro'))

    except IntegrityError:
        # Trata a IntegrityError (para condições de corrida)
        db.session.rollback()
        return render_simple_page("Erro de Violação",
                                  "Erro de violação de restrição UNIQUE. Tente novamente ou verifique se o E-mail/CPF já foi cadastrado.",
                                  tipo='error')

    except Exception as e:
        # Trata quaisquer outros erros inesperados
        db.session.rollback()
        return render_simple_page("Erro Inesperado", f"Erro: Não foi possível cadastrar o funcionário. Detalhes: {e}",
                                  tipo='error')


# Rota de sucesso
@app.route('/sucesso')
def sucesso_cadastro():
    return render_simple_page("Cadastro Realizado", "Os dados foram salvos no banco de dados.")


# ===============================================
# 4. INICIALIZAÇÃO DO SERVIDOR
# ===============================================
if __name__ == '__main__':
    # CRIA AS TABELAS NO BANCO DE DADOS (roda apenas se não existirem)
    with app.app_context():
        db.create_all()

    app.run(debug=True)
