import os
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/youtube.readonly']
CLIENT_SECRETS_FILE = 'client_secret.json'
TOKEN_FILE = 'token.json'

def get_authenticated_service():
    """Autentica e retorna o serviço do YouTube."""
    creds = None
    
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    
    return build('youtube', 'v3', credentials=creds)

def get_user_feed(youtube):
    """Obtém o feed do usuário (inscrições e atividades recentes)."""
    feed = []
    
    # 1. Obter inscrições do usuário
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
    
    # 2. Obter atividades recentes
    activities = youtube.activities().list(
        part='snippet,contentDetails',
        mine=True,
        maxResults=50
    ).execute()
    
    for activity in activities.get('items', []):
        snippet = activity['snippet']
        content_details = activity.get('contentDetails', {})
        
        item = {
            'type': activity['kind'],
            'title': snippet.get('title', ''),
            'description': snippet.get('description', ''),
            'published_at': snippet.get('publishedAt', ''),
            'channel_title': snippet.get('channelTitle', '')
        }
        
        # Adicionar thumbnails
        thumbnails = snippet.get('thumbnails', {})
        if 'default' in thumbnails:
            item['thumbnail'] = thumbnails['default']['url']
        elif 'medium' in thumbnails:
            item['thumbnail'] = thumbnails['medium']['url']
        
        # Adicionar detalhes do vídeo se disponível
        if 'videoId' in content_details.get('videoId', {}):
            item['video_id'] = content_details['videoId']
        elif 'resourceId' in snippet:
            resource = snippet['resourceId']
            if resource.get('kind') == 'youtube#video':
                item['video_id'] = resource.get('videoId', '')
        
        feed.append(item)
    
    return feed

def get_channel_videos(youtube, channel_id, max_results=10):
    """Obtém os vídeos mais recentes de um canal específico."""
    # Obter playlist de uploads do canal
    channel_response = youtube.channels().list(
        part='contentDetails',
        id=channel_id
    ).execute()
    
    if not channel_response.get('items'):
        return []
    
    uploads_playlist_id = channel_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    
    # Obter vídeos da playlist
    playlist_response = youtube.playlistItems().list(
        part='snippet',
        playlistId=uploads_playlist_id,
        maxResults=max_results
    ).execute()
    
    videos = []
    for item in playlist_response.get('items', []):
        snippet = item['snippet']
        videos.append({
            'title': snippet.get('title', ''),
            'description': snippet.get('description', ''),
            'published_at': snippet.get('publishedAt', ''),
            'thumbnail': snippet.get('thumbnails', {}).get('default', {}).get('url', ''),
            'video_id': snippet.get('resourceId', {}).get('videoId', ''),
            'channel_title': snippet.get('channelTitle', '')
        })
    
    return videos

def main():
    """Função principal."""
    print("Iniciando obtenção do feed do YouTube...")
    
    try:
        youtube = get_authenticated_service()
        
        print("\n=== Feed do Usuário ===")
        feed = get_user_feed(youtube)
        
        for i, item in enumerate(feed[:20], 1):
            print(f"\n{i}. {item.get('title', 'Sem título')}")
            print(f"   Canal: {item.get('channel_title', 'Desconhecido')}")
            print(f"   Data: {item.get('published_at', 'N/A')}")
            if item.get('video_id'):
                print(f"   Link: https://www.youtube.com/watch?v={item['video_id']}")
        
        print(f"\nTotal de itens no feed: {len(feed)}")
        
        # Salvar feed em JSON para uso posterior
        with open('feed.json', 'w', encoding='utf-8') as f:
            json.dump(feed, f, ensure_ascii=False, indent=2)
        
        print("\nFeed salvo em feed.json")
        
    except Exception as e:
        print(f"Erro: {e}")
        print("\nVerifique se:")
        print("1. Você criou o arquivo client_secret.json")
        print("2. Habilitou a YouTube Data API v3 no Google Cloud Console")
        print("3. Configurou os redirecionamentos OAuth corretamente")

if __name__ == '__main__':
    main()
