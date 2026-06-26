import os
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/youtube.readonly']
OUTPUT_FILE = 'feed.json'

def get_authenticated_service():
    """Autentica e retorna o serviço do YouTube."""
    creds = None
    
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'client_secret.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    
    return build('youtube', 'v3', credentials=creds)

def get_user_feed(youtube):
    """Obtém o feed do usuário."""
    feed = []
    
    # Obter inscrições
    print("Obtendo inscrições...")
    subscriptions = youtube.subscriptions().list(
        part='snippet',
        mine=True,
        maxResults=50
    ).execute()
    
    channel_ids = []
    for sub in subscriptions.get('items', []):
        channel_id = sub['snippet']['resourceId']['channelId']
        channel_title = sub['snippet']['title']
        channel_ids.append({
            'id': channel_id,
            'title': channel_title
        })
    
    print(f"Encontradas {len(channel_ids)} inscrições")
    
    # Obter atividades recentes
    print("Obtendo atividades recentes...")
    activities = youtube.activities().list(
        part='snippet,contentDetails',
        mine=True,
        maxResults=50
    ).execute()
    
    for activity in activities.get('items', []):
        snippet = activity['snippet']
        
        item = {
            'type': activity['kind'],
            'title': snippet.get('title', ''),
            'description': snippet.get('description', ''),
            'published_at': snippet.get('publishedAt', ''),
            'channel_title': snippet.get('channelTitle', '')
        }
        
        # Thumbnails
        thumbnails = snippet.get('thumbnails', {})
        if 'high' in thumbnails:
            item['thumbnail'] = thumbnails['high']['url']
        elif 'medium' in thumbnails:
            item['thumbnail'] = thumbnails['medium']['url']
        elif 'default' in thumbnails:
            item['thumbnail'] = thumbnails['default']['url']
        
        # Video ID
        if 'resourceId' in snippet:
            resource = snippet['resourceId']
            if resource.get('kind') == 'youtube#video':
                item['video_id'] = resource.get('videoId', '')
                item['url'] = f"https://www.youtube.com/watch?v={item['video_id']}"
        
        feed.append(item)
    
    print(f"Obtidos {len(feed)} itens no feed")
    
    return {
        'version': '1.0.0',
        'title': 'YouTube Feed',
        'description': 'Feed completo do YouTube baseado na conta do usuário',
        'generated_at': __import__('datetime').datetime.utcnow().isoformat() + 'Z',
        'items': feed,
        'subscriptions': channel_ids,
        'total': len(feed)
    }

def main():
    """Função principal."""
    print("=== Gerador de Feed YouTube para MSX ===")
    
    try:
        youtube = get_authenticated_service()
        feed_data = get_user_feed(youtube)
        
        # Salvar feed
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(feed_data, f, ensure_ascii=False, indent=2)
        
        print(f"\nFeed salvo em {OUTPUT_FILE}")
        print(f"Total de itens: {feed_data['total']}")
        print(f"Total de inscrições: {len(feed_data['subscriptions'])}")
        
        print("\n=== Para usar no MSX ===")
        print("1. Faça upload deste repositório no GitHub")
        print(f"2. Use o link raw: https://raw.githubusercontent.com/SEU_USER/REPO/main/{OUTPUT_FILE}")
        print("3. No MSX, adicione o link como nova fonte")
        
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == '__main__':
    main()
