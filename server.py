import os
import json
from flask import Flask, jsonify, request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

app = Flask(__name__)

SCOPES = ['https://www.googleapis.com/auth/youtube.readonly']
CONFIG_FILE = 'msx_config.json'

def load_config():
    """Carrega configuração do MSX."""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {}

def get_authenticated_service(config):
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
    
    # Obter atividades recentes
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
    
    return {
        'version': '1.0.0',
        'title': 'YouTube Feed',
        'description': 'Feed completo do YouTube',
        'items': feed,
        'subscriptions': channel_ids,
        'total': len(feed)
    }

@app.route('/feed.json')
def feed_json():
    """Endpoint principal que retorna o feed em JSON."""
    try:
        config = load_config()
        youtube = get_authenticated_service(config)
        feed_data = get_user_feed(youtube)
        return jsonify(feed_data)
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': 'Erro ao obter feed do YouTube'
        }), 500

@app.route('/config', methods=['GET', 'POST'])
def config():
    """Endpoint para configurar o addon."""
    if request.method == 'GET':
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                return jsonify(json.load(f))
        return jsonify({})
    
    elif request.method == 'POST':
        data = request.get_json()
        with open(CONFIG_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        return jsonify({'status': 'ok'})

@app.route('/health')
def health():
    """Endpoint de health check."""
    return jsonify({'status': 'ok'})

@app.route('/')
def index():
    """Página inicial com informações do addon."""
    return jsonify({
        'name': 'YouTube Feed MSX',
        'version': '1.0.0',
        'endpoints': {
            'feed': '/feed.json',
            'config': '/config',
            'health': '/health'
        },
        'description': 'Addon para Media Station X que mostra o feed completo do YouTube'
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
