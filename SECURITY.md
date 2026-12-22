# Política de Segurança e Privacidade (LGPD)

O **Sistema de Gestão de Estágios FAMED/UFPA** processa informações acadêmicas de estudantes e preceptores (nomes, matrículas, CRG, e-mails institucionais, telefones e históricos escolares). Por isso, segurança e proteção de dados são tratados como prioridade.

---

## 1. Modelo de Operação e Proteção de Dados

- **Processamento 100% local:** Quando instalado via `Instalador_Estagio_FAMED.exe`, o sistema executa exclusivamente em `127.0.0.1` no computador do operador, sem servidor externo compartilhado.
- **Isolamento de dados do usuário:** O banco `db.sqlite3`, anexos temporários (`media/`) e exportações ficam armazenados em `%LOCALAPPDATA%\EstagioFAMED` no computador local.
- **Bloqueio de dados sensíveis no Git:** O `.gitignore` bloqueia extensões de dados e exportações (`.xlsx`, `.xls`, `.csv`, `.pdf`, `.docx`, `.zip`, `.sqlite3`, `media/`).
- **Uso temporário de links do Google Drive:** A extração automática de CRG via links do Drive lê apenas arquivos disponibilizados como leitura pública temporária. Após concluir a importação na etapa de auditoria, recomenda-se retornar imediatamente a pasta do Google Drive para acesso **Restrito**.

---

## 2. Boas Práticas para Quem Opera o Sistema

1. Não compartilhe pastas contendo `db.sqlite3` ou históricos escolares brutos em canais públicos.
2. Armazene os arquivos oficiais exportados (Ofícios, Planilhas de Auditoria e Certificados) apenas nos diretórios institucionais autorizados da equipe.
3. Mantenha o acesso ao computador da secretaria/direção protegido por senha de sessão do Windows.
4. Ao atualizar o aplicativo para uma nova versão, baixe o `Instalador_Estagio_FAMED.exe` exclusivamente pela página oficial de **Releases** do repositório.

---

## 3. Como Reportar Vulnerabilidades ou Vazamentos

**Não abra uma Issue pública** para relatar falhas de segurança ou exposição acidental de dados pessoais.

Em vez disso:
1. Utilize a aba **Security → Advisories → Report a vulnerability** no repositório do GitHub, **ou**
2. Entre em contato diretamente com o mantenedor do repositório (`Anders0nlima` / `andersoncon85@gmail.com`) descrevendo:
   - O comportamento encontrado;
   - Passos para reproduzir;
   - Eventual arquivo, rota ou versão afetada.

Assim que confirmado, o problema será corrigido prioritariamente antes de qualquer divulgação pública.
