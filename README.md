# YouTube Feed para Media Station X

Addon para MSX que mostra o feed completo do YouTube baseado na conta do usuário.

## Funcionalidades

- Feed completo com vídeos das inscrições
- Atividades recentes
- Thumbnails em alta resolução
- Links diretos para os vídeos
- Exportação via GitHub para uso no MSX

## Configuração Rápida

### 1. Criar Projeto no Google Cloud Console

1. Acesse https://console.cloud.google.com/
2. Crie um novo projeto
3. Ative a YouTube Data API v3
4. Crie credenciais OAuth (Desktop app)
5. Baixe o JSON e salve como `client_secret.json`

### 2. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 3. Gerar Feed

```bash
python generate_feed.py
```

Na primeira execução, será aberto um navegador para autenticação.

### 4. Hospedar no GitHub

1. Crie um repositório no GitHub
2. Faça upload dos arquivos
3. O link raw do feed será:
   ```
   https://raw.githubusercontent.com/SEU_USER/REPO/main/feed.json
   ```

### 5. Usar no MSX

1. No MSX, vá em "Adicionar Fonte"
2. Cole o link raw do GitHub
3. O feed será carregado automaticamente

## Arquivos

- `generate_feed.py` - Gera o feed JSON
- `server.py` - Servidor HTTP (opcional)
- `feed.json` - Feed gerado (gitignore)
- `client_secret.json` - Credenciais (gitignore)
- `msx-addon.json` - Configuração do addon

## Usando Servidor Local

Se preferir rodar um servidor local:

```bash
python server.py
```

O servidor estará disponível em `http://localhost:5000/feed.json`

## Atualizando o Feed

Para atualizar o feed no GitHub:

```bash
python generate_feed.py
git add feed.json
git commit -m "Atualizar feed"
git push
```

O MSX vai buscar o feed automaticamente baseado no `refresh_interval`.

## Estrutura do JSON

```json
{
  "version": "1.0.0",
  "title": "YouTube Feed",
  "items": [
    {
      "type": "youtube#activity",
      "title": "Título do Vídeo",
      "description": "Descrição",
      "published_at": "2024-01-01T00:00:00Z",
      "channel_title": "Nome do Canal",
      "thumbnail": "https://i.ytimg.com/...",
      "video_id": "VIDEO_ID",
      "url": "https://www.youtube.com/watch?v=VIDEO_ID"
    }
  ],
  "subscriptions": [
    {
      "id": "CHANNEL_ID",
      "title": "Nome do Canal"
    }
  ],
  "total": 50
}
```

## Limitações

- Quota da API: 10.000 unidades/dia
- Máximo de 50 inscrições por requisição
- Feed atualizado a cada 5 minutos

## Solução de Problemas

**Erro de autenticação:**
- Verifique se o `client_secret.json` está correto
- Verifique se a YouTube API está habilitada

**Feed vazio:**
- Verifique se a conta tem inscrições
- Verifique as permissões OAuth

**MSX não carrega:**
- Verifique se o link raw está correto
- Teste o link no navegador

## Referências

- [YouTube Data API v3](https://developers.google.com/youtube/v3)
- [Media Station X](https://github.com/nickaknudson/msx)
