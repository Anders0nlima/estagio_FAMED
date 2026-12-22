# Contribuindo com o Sistema de Estágios FAMED/UFPA

Obrigado pelo interesse em melhorar o sistema de gestão e classificação de estágios da FAMED/UFPA! Este guia explica como configurar o ambiente de desenvolvimento, validar alterações e manter a segurança dos dados acadêmicos.

---

## 1. Configuração do Ambiente Local

### Pré-requisitos
- Python **3.10+** (recomendado 3.12 ou 3.13)
- Git
- *(Opcional, apenas para gerar o instalador Windows)* [Inno Setup 6](https://jrsoftware.org/isinfo.php)

### Passo a passo
```powershell
git clone https://github.com/Anders0nlima/estagio_FAMED.git
cd estagio_FAMED

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/`.

---

## 2. Regra Crítica de Privacidade (LGPD)

Este projeto manipula dados reais de discentes e docentes durante o uso local. **Nunca envie arquivos com dados pessoais para o repositório**, incluindo:
- Planilhas `.xlsx`, `.xls` ou `.csv`
- Documentos `.pdf`, `.docx` ou pacotes `.zip`
- Banco de dados `db.sqlite3` e pasta `media/`
- Arquivos dentro de `teste_fluxo/` ou logs locais

Antes de qualquer `git commit`, confira sempre o `git status` para garantir que nenhum dado sensível esteja sendo rastreado.

---

## 3. Padrões de Código e Testes

Antes de abrir um Pull Request ou enviar commits para a `main`:

1. **Verifique a integridade do Django:**
   ```powershell
   python manage.py check
   ```
2. **Execute a suíte de testes automatizados:**
   ```powershell
   pytest test_classificador.py -v
   ```
3. *(Se alterou regras de classificação, telas principais ou exportações)* **Execute o teste de fluxo completo:**
   ```powershell
   python teste_fluxo/teste_e2e_runner.py
   ```
4. **Se alterou interface, empacotamento ou arquivos estáticos:** gere e teste novamente o instalador Windows:
   ```powershell
   python packaging/build_installer.py
   ```

---

## 4. Padrão de Commits e Fluxo de Contribuição

1. Crie uma branch descritiva a partir da `main`:
   - `feat/nome-da-funcionalidade`
   - `fix/descricao-do-ajuste`
2. Siga o padrão de mensagens adotado no repositório:
   - `feat: ...` ou `feat(escopo): ...` para novas funcionalidades
   - `fix: ...` ou `fix(ui): ...` para correções
   - `docs: ...` para atualizações de documentação
3. Garanta que todos os testes passem sem erros antes de enviar o Pull Request.
